"""API endpoints for Spark-based rule analysis"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List, Optional
from pydantic import BaseModel
import pandas as pd
from datetime import datetime

from ..agents.spark_rule_agent import SparkRuleBasedAgent
from ..intelligence.tools import Evaluator
from ..data_governance.storage import SecurityAudit

router = APIRouter(prefix="/api/spark-analysis", tags=["spark-analysis"])


class SparkAnalysisRequest(BaseModel):
    """Request model for Spark analysis"""
    data: List[Dict[str, Any]]  # DataFrame rows as dictionaries
    vertical: Optional[str] = "provider_network"
    limit: Optional[int] = None
    dry_run: bool = False


class SparkTableAnalysisRequest(BaseModel):
    """Request model for analyzing data directly from Spark table"""
    table_name: str
    vertical: Optional[str] = "provider_network"
    limit: Optional[int] = None
    dry_run: bool = False


@router.post("/analyze")
async def analyze_spark_data(request: SparkAnalysisRequest):
    """Analyze Spark DataFrame through rule engine"""
    import traceback
    import sys
    
    try:
        # Convert data to DataFrame
        df = pd.DataFrame(request.data)
        
        if len(df) == 0:
            raise HTTPException(status_code=400, detail="No data provided")
        
        # Limit dataset size to prevent memory issues
        MAX_ROWS_FOR_TRAINING = 10000  # Limit training to 10k rows
        if len(df) > MAX_ROWS_FOR_TRAINING:
            print(f"⚠ Large dataset ({len(df)} rows). Limiting training to {MAX_ROWS_FOR_TRAINING} rows.")
            df_for_training = df.head(MAX_ROWS_FOR_TRAINING)
        else:
            df_for_training = df
        
        # Initialize agent
        evaluator = Evaluator()
        audit = SecurityAudit()
        agent = SparkRuleBasedAgent(evaluator, audit)
        
        # Process DataFrame (train ML models on full dataset)
        try:
            results = agent.process_dataframe(
                df=df,
                df_for_training=df_for_training,  # Use limited dataset for training
                limit=request.limit,
                vertical=request.vertical,
                train_ml_models=True  # Train ML models on the data
            )
        except Exception as process_error:
            print(f"Error in process_dataframe: {process_error}")
            print(traceback.format_exc())
            raise HTTPException(
                status_code=500, 
                detail=f"Error processing data: {str(process_error)}"
            )
        
        # Aggregate results (with error handling)
        try:
            total_insights = sum(len(r.get("insights", [])) for r in results)
            total_signals = sum(len(r.get("signals", [])) for r in results)
            total_leads = sum(len(r.get("leads", [])) for r in results)
            total_actions = sum(len(r.get("actions", [])) for r in results)
            
            # ML Analysis Statistics
            ml_stats = {
                "total_ml_detections": 0,
                "total_rule_detections": 0,
                "med_spend_anomalies": 0,
                "denial_anomalies": 0,
                "both_anomalies": 0,
                "avg_med_spend_score": 0.0,
                "avg_denial_score": 0.0,
                "ml_trained": agent.anomaly_detector.med_spend_trained or agent.anomaly_detector.denial_trained
            }
            
            med_spend_scores = []
            denial_scores = []
            
            for r in results:
                ml_analysis = r.get("ml_analysis", {})
                if ml_analysis.get("ml_detection_method") == "ml_based":
                    ml_stats["total_ml_detections"] += 1
                else:
                    ml_stats["total_rule_detections"] += 1
                
                anomaly_flags = r.get("anomaly_flags", {})
                if anomaly_flags.get("med_spend"):
                    ml_stats["med_spend_anomalies"] += 1
                if anomaly_flags.get("denial"):
                    ml_stats["denial_anomalies"] += 1
                if anomaly_flags.get("med_spend") and anomaly_flags.get("denial"):
                    ml_stats["both_anomalies"] += 1
                
                # Collect scores
                med_score = ml_analysis.get("med_spend_anomaly_score")
                if med_score is not None:
                    med_spend_scores.append(med_score)
                
                denial_score = ml_analysis.get("denial_anomaly_score")
                if denial_score is not None:
                    denial_scores.append(denial_score)
            
            # Calculate averages
            if med_spend_scores:
                ml_stats["avg_med_spend_score"] = sum(med_spend_scores) / len(med_spend_scores)
            if denial_scores:
                ml_stats["avg_denial_score"] = sum(denial_scores) / len(denial_scores)
            
        except Exception as agg_error:
            print(f"Error aggregating results: {agg_error}")
            total_insights = total_signals = total_leads = total_actions = 0
            ml_stats = {}
        
        # Clean results for JSON serialization (handle numpy types)
        def clean_for_json(obj):
            """Recursively clean objects for JSON serialization"""
            if isinstance(obj, dict):
                return {k: clean_for_json(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [clean_for_json(item) for item in obj]
            elif hasattr(obj, 'item'):  # numpy scalar
                return obj.item()
            elif hasattr(obj, 'tolist'):  # numpy array
                return obj.tolist()
            elif isinstance(obj, (int, float, str, bool)) or obj is None:
                return obj
            else:
                return str(obj)
        
        cleaned_results = clean_for_json(results)
        
        return {
            "analysis_id": f"spark_{datetime.now().timestamp()}",
            "timestamp": datetime.now().isoformat(),
            "rows_processed": len(results),
            "total_insights": total_insights,
            "total_signals": total_signals,
            "total_leads": total_leads,
            "total_actions": total_actions,
            "results": cleaned_results,
            "summary": {
                "records_with_insights": sum(1 for r in results if r.get("insights")),
                "records_with_signals": sum(1 for r in results if r.get("signals")),
                "records_with_leads": sum(1 for r in results if r.get("leads")),
                "records_with_actions": sum(1 for r in results if r.get("actions")),
            },
            "ml_analysis": ml_stats,  # Add ML statistics
            "dry_run": request.dry_run
        }
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Log full traceback for debugging
        error_trace = traceback.format_exc()
        print(f"❌ Error in analyze_spark_data: {e}")
        print(error_trace)
        sys.stderr.write(f"Error: {error_trace}\n")
        raise HTTPException(
            status_code=500, 
           detail=f"Error analyzing Spark data: {str(e)}"
       )


@router.post("/analyze-from-spark")
async def analyze_from_spark_table(request: SparkTableAnalysisRequest):
    """
    Analyze data directly from a Spark table (e.g., loaded CSV data).
    This endpoint reads data from Spark and processes it through the rule engine.
    """
    import traceback
    import sys
    
    try:
        from ..data_sources.connectors import SparkConnector
        
        # Connect to Spark and read the table
        connector = SparkConnector()
        config = {
            "master": "local[*]",
            "app_name": "QuBit",
            "warehouse_dir": "/tmp/spark-warehouse"
        }
        
        # Try to connect to Spark (may fail due to Java compatibility, but that's OK)
        connected = False
        try:
            connected = connector.connect(config)
        except Exception as conn_error:
            # Spark connection may fail, but we can still read from parquet files
            print(f"⚠ Spark connection failed (this is OK if using parquet fallback): {conn_error}")
            print("   Will attempt to read from parquet files directly...")
        
        # Read data from Spark table (or parquet fallback)
        try:
            df = connector.read_data(table=request.table_name, limit=request.limit)
            if df is None or len(df) == 0:
                raise HTTPException(
                    status_code=404,
                    detail=f"Table '{request.table_name}' not found or empty. Make sure you've loaded the CSV data into Spark/parquet first. You can load data using: python scripts/load_csv_to_spark_pandas.py <csv_file>"
                )
        except HTTPException:
            # Re-raise HTTP exceptions
            raise
        except Exception as read_error:
            error_msg = str(read_error)
            # Provide helpful error message
            if "not found" in error_msg.lower() or "does not exist" in error_msg.lower():
                raise HTTPException(
                    status_code=404,
                    detail=f"Table '{request.table_name}' not found. Available options:\n1. Load CSV data using: python scripts/load_csv_to_spark_pandas.py <csv_file>\n2. Or use the 'Selected Provider' mode instead of 'All CSV Data'"
                )
            raise HTTPException(
                status_code=500,
                detail=f"Error reading from Spark table '{request.table_name}': {error_msg}"
            )
        
        print(f"📊 Loaded {len(df)} rows from Spark table '{request.table_name}'")
        
        # Limit dataset size for training to prevent memory issues
        MAX_ROWS_FOR_TRAINING = 10000
        if len(df) > MAX_ROWS_FOR_TRAINING:
            print(f"⚠ Large dataset ({len(df)} rows). Limiting training to {MAX_ROWS_FOR_TRAINING} rows.")
            df_for_training = df.head(MAX_ROWS_FOR_TRAINING)
        else:
            df_for_training = df
        
        # Initialize agent
        evaluator = Evaluator()
        audit = SecurityAudit()
        agent = SparkRuleBasedAgent(evaluator, audit)
        
        # Process DataFrame
        try:
            # Log available columns for debugging
            print(f"📋 Available columns in DataFrame: {list(df.columns)[:10]}...")
            
            results = agent.process_dataframe(
                df=df,
                df_for_training=df_for_training,
                limit=request.limit,  # Can limit results for display
                vertical=request.vertical,
                train_ml_models=True
            )
        except Exception as process_error:
            error_msg = str(process_error)
            error_trace = traceback.format_exc()
            print(f"❌ Error in process_dataframe: {error_msg}")
            print(error_trace)
            # Provide more helpful error message
            if "not in index" in error_msg or "not found" in error_msg.lower():
                raise HTTPException(
                    status_code=500,
                    detail=f"Column mismatch error: {error_msg}. Available columns: {list(df.columns)[:10]}. Please ensure your CSV has the required columns."
                )
            raise HTTPException(
                status_code=500,
                detail=f"Error processing data: {error_msg}"
            )
        
        # Aggregate results (same as analyze endpoint)
        try:
            total_insights = sum(len(r.get("insights", [])) for r in results)
            total_signals = sum(len(r.get("signals", [])) for r in results)
            total_leads = sum(len(r.get("leads", [])) for r in results)
            total_actions = sum(len(r.get("actions", [])) for r in results)
            
            # ML Analysis Statistics
            ml_stats = {
                "total_ml_detections": 0,
                "total_rule_detections": 0,
                "med_spend_anomalies": 0,
                "denial_anomalies": 0,
                "both_anomalies": 0,
                "avg_med_spend_score": 0.0,
                "avg_denial_score": 0.0,
                "ml_trained": agent.anomaly_detector.med_spend_trained or agent.anomaly_detector.denial_trained
            }
            
            med_spend_scores = []
            denial_scores = []
            
            for r in results:
                ml_analysis = r.get("ml_analysis", {})
                if ml_analysis.get("ml_detection_method") == "ml_based":
                    ml_stats["total_ml_detections"] += 1
                else:
                    ml_stats["total_rule_detections"] += 1
                
                anomaly_flags = r.get("anomaly_flags", {})
                if anomaly_flags.get("med_spend"):
                    ml_stats["med_spend_anomalies"] += 1
                if anomaly_flags.get("denial"):
                    ml_stats["denial_anomalies"] += 1
                if anomaly_flags.get("med_spend") and anomaly_flags.get("denial"):
                    ml_stats["both_anomalies"] += 1
                
                med_score = ml_analysis.get("med_spend_anomaly_score")
                if med_score is not None:
                    med_spend_scores.append(med_score)
                
                denial_score = ml_analysis.get("denial_anomaly_score")
                if denial_score is not None:
                    denial_scores.append(denial_score)
            
            if med_spend_scores:
                ml_stats["avg_med_spend_score"] = sum(med_spend_scores) / len(med_spend_scores)
            if denial_scores:
                ml_stats["avg_denial_score"] = sum(denial_scores) / len(denial_scores)
            
        except Exception as agg_error:
            print(f"Error aggregating results: {agg_error}")
            total_insights = total_signals = total_leads = total_actions = 0
            ml_stats = {}
        
        # Clean results for JSON serialization
        def clean_for_json(obj):
            if isinstance(obj, dict):
                return {k: clean_for_json(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [clean_for_json(item) for item in obj]
            elif hasattr(obj, 'item'):
                return obj.item()
            elif hasattr(obj, 'tolist'):
                return obj.tolist()
            elif isinstance(obj, (int, float, str, bool)) or obj is None:
                return obj
            else:
                return str(obj)
        
        cleaned_results = clean_for_json(results)
        
        return {
            "analysis_id": f"spark_table_{datetime.now().timestamp()}",
            "timestamp": datetime.now().isoformat(),
            "rows_processed": len(results),
            "total_insights": total_insights,
            "total_signals": total_signals,
            "total_leads": total_leads,
            "total_actions": total_actions,
            "results": cleaned_results,
            "summary": {
                "records_with_insights": sum(1 for r in results if r.get("insights")),
                "records_with_signals": sum(1 for r in results if r.get("signals")),
                "records_with_leads": sum(1 for r in results if r.get("leads")),
                "records_with_actions": sum(1 for r in results if r.get("actions")),
            },
            "ml_analysis": ml_stats,
            "dry_run": request.dry_run,
            "source": f"Spark table: {request.table_name}"  # Indicate data source
        }
    
    except HTTPException:
        raise
    except Exception as e:
        error_trace = traceback.format_exc()
        print(f"❌ Error in analyze_from_spark_table: {e}")
        print(error_trace)
        sys.stderr.write(f"Error: {error_trace}\n")
        raise HTTPException(
            status_code=500,
            detail=f"Error analyzing Spark table data: {str(e)}"
        )


@router.post("/analyze-batch")
async def analyze_spark_data_batch(
    table_name: str,
    vertical: Optional[str] = "provider_network",
    limit: Optional[int] = 100,
    dry_run: bool = False
):
    """Analyze Spark table in batch (for large datasets)"""
    try:
        from ..data_sources.connectors import SparkConnector
        
        # Connect to Spark
        connector = SparkConnector()
        config = {
            "master": "local[*]",
            "app_name": "QuBit",
            "warehouse_dir": "/tmp/spark-warehouse"
        }
        
        if not connector.connect(config):
            raise HTTPException(status_code=500, detail="Failed to connect to Spark")
        
        # Read data
        df = connector.read_data(table=table_name, limit=limit)
        
        if len(df) == 0:
            raise HTTPException(status_code=404, detail=f"Table '{table_name}' is empty or not found")
        
        # Initialize agent
        evaluator = Evaluator()
        audit = SecurityAudit()
        agent = SparkRuleBasedAgent(evaluator, audit)
        
        # Process DataFrame
        results = agent.process_dataframe(
            df=df,
            limit=limit,
            vertical=vertical
        )
        
        # Aggregate results
        total_insights = sum(len(r.get("insights", [])) for r in results)
        total_signals = sum(len(r.get("signals", [])) for r in results)
        total_leads = sum(len(r.get("leads", [])) for r in results)
        total_actions = sum(len(r.get("actions", [])) for r in results)
        
        return {
            "analysis_id": f"spark_batch_{datetime.now().timestamp()}",
            "timestamp": datetime.now().isoformat(),
            "table_name": table_name,
            "rows_processed": len(results),
            "total_insights": total_insights,
            "total_signals": total_signals,
            "total_leads": total_leads,
            "total_actions": total_actions,
            "results": results[:10],  # Return first 10 for preview
            "summary": {
                "records_with_insights": sum(1 for r in results if r.get("insights")),
                "records_with_signals": sum(1 for r in results if r.get("signals")),
                "records_with_leads": sum(1 for r in results if r.get("leads")),
                "records_with_actions": sum(1 for r in results if r.get("actions")),
            },
            "dry_run": dry_run
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing Spark table: {str(e)}")

