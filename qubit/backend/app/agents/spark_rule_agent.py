"""Spark-based Rule Agent - Processes Spark DataFrames through rule engine"""

from typing import Dict, Any, List, Optional
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    pd = None

from ..rules.flow_executor import FlowExecutor
from ..intelligence.ml_models import AnomalyDetectorML
from ..intelligence.tools import Evaluator
from ..data_governance.storage import SecurityAudit
import uuid


class SparkRuleBasedAgent:
    """Process Spark DataFrame rows through rule-based pipeline"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit, rule_file: Optional[str] = None):
        """Initialize Spark rule-based agent"""
        self.agent_id = "spark_rule_based"
        self.evaluator = evaluator
        self.audit = audit
        self.flow_executor = FlowExecutor(rule_file)
        self.anomaly_detector = AnomalyDetectorML()
    
    def process_dataframe(
        self,
        df: Any,  # pd.DataFrame or similar
        limit: Optional[int] = None,
        vertical: str = "provider_network",
        train_ml_models: bool = True,
        df_for_training: Optional[Any] = None  # Optional separate dataset for training
    ) -> List[Dict[str, Any]]:
        """Process DataFrame rows through rule engine"""
        if not PANDAS_AVAILABLE:
            raise ImportError("pandas is required for Spark analysis")
        
        results = []
        
        # Limit rows if specified (but keep full dataset for training)
        if df_for_training is None:
            df_for_training = df.copy() if hasattr(df, 'copy') else df
        
        if limit:
            df = df.head(limit)
        
        total_rows = len(df)
        self.evaluator.log("info", f"Processing {total_rows} rows through rule engine")
        
        # Train ML models on the training dataset (if not already trained)
        # For single row analysis, we'll use rule-based detection but still try to train
        if train_ml_models and not (self.anomaly_detector.med_spend_trained or self.anomaly_detector.denial_trained):
            try:
                self.evaluator.log("info", f"Training ML anomaly detection models on {len(df_for_training)} rows...")
                # Limit training dataset to prevent memory issues
                if len(df_for_training) > 10000:
                    df_for_training = df_for_training.head(10000)
                    self.evaluator.log("info", f"Limited training dataset to 10,000 rows for performance")
                
                # For very small datasets (1-2 rows), create synthetic data for training
                if len(df_for_training) < 3:
                    # Create synthetic variations for training
                    import pandas as pd
                    import numpy as np
                    synthetic_rows = []
                    for _ in range(10):
                        row = df_for_training.iloc[0].copy() if len(df_for_training) > 0 else {}
                        # Add some variation - only modify columns that exist
                        if 'med_spend_change_pct' in row:
                            row['med_spend_change_pct'] = row.get('med_spend_change_pct', 0) + (np.random.randn() * 10)
                        if 'denial_rate_change_pct' in row:
                            row['denial_rate_change_pct'] = row.get('denial_rate_change_pct', 0) + (np.random.randn() * 5)
                        # Don't add columns that don't exist in the original data
                        synthetic_rows.append(row)
                    df_for_training = pd.DataFrame(synthetic_rows)
                    self.evaluator.log("info", f"Created synthetic training data ({len(df_for_training)} rows) for ML model training")
                
                self.anomaly_detector.train_models(df_for_training)
                if self.anomaly_detector.med_spend_trained or self.anomaly_detector.denial_trained:
                    self.evaluator.log("info", "✓ ML models trained successfully")
                else:
                    self.evaluator.log("info", "⚠ ML models not trained, using rule-based fallback")
            except Exception as e:
                import traceback
                error_msg = f"Could not train ML models: {e}"
                self.evaluator.log("warning", error_msg)
                print(f"⚠ {error_msg}")
                print(traceback.format_exc())
                # Continue with rule-based fallback
        
        # Process rows with progress tracking
        processed = 0
        errors = 0
        for idx, row in df.iterrows():
            try:
                # Extract context from DataFrame row
                context = self._extract_context_from_row(row)
                
                # Run ML anomaly detection (if flags not already set)
                ml_analysis = {
                    "anomaly_med_spend_flag": False,
                    "anomaly_denial_flag": False,
                    "med_spend_anomaly_score": None,
                    "denial_anomaly_score": None,
                    "ml_detection_method": "rule_based"  # Default to rule-based
                }
                
                if not context.get("anomaly_med_spend_flag") and not context.get("anomaly_denial_flag"):
                    try:
                        anomaly_flags = self.anomaly_detector.detect_anomalies(context)
                        context.update(anomaly_flags)
                        ml_analysis.update(anomaly_flags)
                    except Exception as ml_error:
                        # If ML detection fails, continue with rule-based
                        self.evaluator.log("warning", f"ML detection failed for row {idx}: {ml_error}")
                
                # Get anomaly scores if ML models are trained
                if self.anomaly_detector.med_spend_trained or self.anomaly_detector.denial_trained:
                    try:
                        import pandas as pd
                        df_row = pd.DataFrame([context])
                        
                        if self.anomaly_detector.med_spend_trained:
                            # Ensure required features exist
                            required_features = self.anomaly_detector.med_spend_model.feature_names
                            missing_features = [f for f in required_features if f not in df_row.columns]
                            if missing_features:
                                # Add missing features with default values
                                for feat in missing_features:
                                    df_row[feat] = 0.0
                            
                            scores = self.anomaly_detector.med_spend_model.predict_anomaly_scores(df_row)
                            ml_analysis["med_spend_anomaly_score"] = float(scores[0]) if len(scores) > 0 else None
                        
                        if self.anomaly_detector.denial_trained:
                            # Ensure required features exist
                            required_features = self.anomaly_detector.denial_model.feature_names
                            missing_features = [f for f in required_features if f not in df_row.columns]
                            if missing_features:
                                # Add missing features with default values
                                for feat in missing_features:
                                    df_row[feat] = 0.0
                            
                            scores = self.anomaly_detector.denial_model.predict_anomaly_scores(df_row)
                            ml_analysis["denial_anomaly_score"] = float(scores[0]) if len(scores) > 0 else None
                        
                        ml_analysis["ml_detection_method"] = "ml_based"
                    except Exception as score_error:
                        # If score extraction fails, continue with rule-based
                        self.evaluator.log("warning", f"ML score extraction failed: {score_error}")
                        pass
                
                # Store ML analysis in context
                context["ml_analysis"] = ml_analysis
                
                # Execute flow
                try:
                    flow_results = self.flow_executor.execute_flow(context, flow_id="default_flow")
                except Exception as flow_error:
                    self.evaluator.log("error", f"Flow execution failed for row {idx}: {flow_error}")
                    # Create empty flow results to continue
                    flow_results = {
                        "insights": [],
                        "signals": [],
                        "leads": [],
                        "actions": []
                    }
                
                # Build result (ensure all values are JSON-serializable)
                result = {
                    "record_id": str(context.get("record_id", idx)),
                    "provider_tin": str(context.get("provider_tin", "UNKNOWN")),
                    "business_category": str(context.get("business_category", "")),
                    "insights": flow_results.get("insights", []),
                    "signals": flow_results.get("signals", []),
                    "leads": flow_results.get("leads", []),
                    "actions": flow_results.get("actions", []),
                    "ml_analysis": ml_analysis,  # Include ML analysis
                    "anomaly_flags": {
                        "med_spend": bool(context.get("anomaly_med_spend_flag", False)),
                        "denial": bool(context.get("anomaly_denial_flag", False))
                    }
                }
                
                results.append(result)
                processed += 1
                
                # Log progress every 100 rows
                if processed % 100 == 0:
                    self.evaluator.log("info", f"Processed {processed}/{total_rows} rows...")
                    
            except Exception as row_error:
                errors += 1
                self.evaluator.log("error", f"Error processing row {idx}: {row_error}")
                # Continue processing other rows
                if errors > 10:  # Stop if too many errors
                    self.evaluator.log("error", f"Too many errors ({errors}), stopping processing")
                    break
                continue
        
        self.evaluator.log("info", f"Processed {processed} rows successfully ({errors} errors)")
        return results
    
    def _extract_context_from_row(self, row: Any) -> Dict[str, Any]:  # pd.Series or dict
        """Extract context from DataFrame row"""
        if not PANDAS_AVAILABLE:
            raise ImportError("pandas is required for Spark analysis")
        
        context = {}
        
        # Convert row to dict if it's a Series
        if hasattr(row, 'to_dict'):
            row_dict = row.to_dict()
        elif isinstance(row, dict):
            row_dict = row
        else:
            # Try to convert to dict
            row_dict = dict(row) if hasattr(row, '__iter__') else {}
        
        # Map DataFrame columns to rule context
        # Handle both snake_case and camelCase column names
        column_mapping = {
            "record_id": "record_id",
            "provider_tin": "provider_tin",
            "business_category": "business_category",
            "med_spend_change_pct": "med_spend_change_pct",
            "denial_rate_change_pct": "denial_rate_change_pct",
            "cpt_pattern": "cpt_pattern",
            "remark_pattern": "remark_pattern",
            "anomaly_med_spend_flag": "anomaly_med_spend_flag",
            "anomaly_denial_flag": "anomaly_denial_flag",
            "anomaly_summary": "anomaly_summary",
            "signal_summary": "signal_summary",
            "signal_impact_med_spend_dollars": "signal_impact_med_spend_dollars",
            "fiscal_year_prev": "fiscal_year_prev",
            "fiscal_year_curr": "fiscal_year_curr",
            "med_spend_prev": "med_spend_prev",
            "med_spend_curr": "med_spend_curr",
            "denial_rate_prev": "denial_rate_prev",
            "denial_rate_curr": "denial_rate_curr",
        }
        
        for col_name, context_key in column_mapping.items():
            if col_name in row_dict:
                value = row_dict[col_name]
                # Handle NaN values
                if pd.isna(value) if PANDAS_AVAILABLE and hasattr(pd, 'isna') else (value is None or (isinstance(value, float) and str(value) == 'nan')):
                    if context_key.endswith("_flag"):
                        context[context_key] = False
                    elif context_key.endswith("_pct") or context_key.endswith("_dollars"):
                        context[context_key] = 0.0
                    else:
                        context[context_key] = None
                else:
                    # Convert boolean strings to actual booleans
                    if isinstance(value, str) and value.lower() in ["true", "false"]:
                        context[context_key] = value.lower() == "true"
                    else:
                        context[context_key] = value
        
        # Set defaults for rule evaluation
        context.setdefault("med_spend_change_pct", 0.0)
        context.setdefault("denial_rate_change_pct", 0.0)
        context.setdefault("business_category", "Payment Integrity")
        context.setdefault("cpt_pattern", "99214/99215")
        context.setdefault("remark_pattern", "Non-covered service")
        context.setdefault("provider_tin", "UNKNOWN")
        context.setdefault("signal_impact_med_spend_dollars", 0.0)
        context.setdefault("forecasted_med_spend_change_pct", 0.0)
        context.setdefault("target_budget_change_pct", 5.0)
        context.setdefault("anomaly_summary", "Anomalies detected")
        context.setdefault("signal_summary", "Signals generated")
        context.setdefault("anomaly_med_spend_flag", False)
        context.setdefault("anomaly_denial_flag", False)
        
        # Ensure numeric fields are actually numbers (not strings or None)
        numeric_fields = [
            "med_spend_change_pct", "denial_rate_change_pct",
            "med_spend_prev", "med_spend_curr",
            "denial_rate_prev", "denial_rate_curr",
            "volume", "forecasted_med_spend_change_pct",
            "target_budget_change_pct", "signal_impact_med_spend_dollars"
        ]
        for field in numeric_fields:
            if field in context:
                try:
                    context[field] = float(context[field]) if context[field] is not None else 0.0
                except (ValueError, TypeError):
                    context[field] = 0.0
            else:
                context[field] = 0.0
        
        # Ensure boolean fields are actually booleans
        boolean_fields = ["anomaly_med_spend_flag", "anomaly_denial_flag"]
        for field in boolean_fields:
            if field in context:
                context[field] = bool(context[field])
            else:
                context[field] = False
        
        # Convert numeric types (legacy code for compatibility)
        if "med_spend_change_pct" in context and not isinstance(context["med_spend_change_pct"], (int, float)):
            try:
                context["med_spend_change_pct"] = float(context["med_spend_change_pct"])
            except:
                context["med_spend_change_pct"] = 0.0
        
        if "denial_rate_change_pct" in context and not isinstance(context["denial_rate_change_pct"], (int, float)):
            try:
                context["denial_rate_change_pct"] = float(context["denial_rate_change_pct"])
            except:
                context["denial_rate_change_pct"] = 0.0
        
        return context

