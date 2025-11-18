"""ML Models for Anomaly Detection - Hybrid Approach"""

from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')


class AnomalyDetectionModel:
    """ML-based Anomaly Detection using Isolation Forest"""
    
    def __init__(self, contamination: float = 0.1, random_state: int = 42):
        """Initialize anomaly detection model"""
        self.model = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_estimators=100
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = []
    
    def train(self, data: pd.DataFrame, features: Optional[List[str]] = None):
        """Train the anomaly detection model"""
        if features is None:
            # Use numeric columns
            features = data.select_dtypes(include=[np.number]).columns.tolist()
        
        if not features:
            raise ValueError("No numeric features found for training")
        
        # For single row or very small datasets, duplicate the data to enable training
        if len(data) < 3:
            # Duplicate rows to have at least 3 samples for training
            data = pd.concat([data] * max(3, 10 - len(data)), ignore_index=True)
        
        self.feature_names = features
        X = data[features].fillna(0)
        
        # Ensure we have at least 2 samples for scaling
        if len(X) < 2:
            X = pd.concat([X, X], ignore_index=True)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled)
        self.is_trained = True
    
    def predict(self, data: pd.DataFrame) -> np.ndarray:
        """Predict anomalies (1 = normal, -1 = anomaly)"""
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        # Only use features that exist in both training and prediction data
        available_features = [f for f in self.feature_names if f in data.columns]
        if not available_features:
            # If no features match, return all normal (1)
            return np.array([1] * len(data))
        
        # If some features are missing, add them with default values
        missing_features = [f for f in self.feature_names if f not in data.columns]
        X = data[available_features].copy()
        if missing_features:
            for feat in missing_features:
                X[feat] = 0.0
            # Reorder columns to match training order
            X = X[self.feature_names]
        else:
            X = X[self.feature_names]
        
        X = X.fillna(0)
        X_scaled = self.scaler.transform(X)
        
        predictions = self.model.predict(X_scaled)
        return predictions
    
    def predict_anomaly_scores(self, data: pd.DataFrame) -> np.ndarray:
        """Get anomaly scores (lower = more anomalous)"""
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        # Only use features that exist in both training and prediction data
        available_features = [f for f in self.feature_names if f in data.columns]
        if not available_features:
            # If no features match, return neutral scores
            return np.array([0.0] * len(data))
        
        # If some features are missing, add them with default values
        missing_features = [f for f in self.feature_names if f not in data.columns]
        X = data[available_features].copy()
        if missing_features:
            for feat in missing_features:
                X[feat] = 0.0
            # Reorder columns to match training order
            X = X[self.feature_names]
        else:
            X = X[self.feature_names]
        
        X = X.fillna(0)
        X_scaled = self.scaler.transform(X)
        
        scores = self.model.score_samples(X_scaled)
        return scores


class AnomalyDetectorML:
    """ML-based Anomaly Detector with fallback to rules"""
    
    def __init__(self):
        """Initialize ML anomaly detector"""
        self.med_spend_model = AnomalyDetectionModel(contamination=0.1)
        self.denial_model = AnomalyDetectionModel(contamination=0.1)
        self.med_spend_trained = False
        self.denial_trained = False
    
    def train_models(self, historical_data: pd.DataFrame):
        """Train models on historical data"""
        try:
            # Train med spend model
            # Use med_spend_change_pct, med_spend_prev, med_spend_curr, or spend_per_claim
            med_spend_features = []
            if "med_spend_change_pct" in historical_data.columns:
                med_spend_features.append("med_spend_change_pct")
            if "med_spend_prev" in historical_data.columns:
                med_spend_features.append("med_spend_prev")
            if "med_spend_curr" in historical_data.columns:
                med_spend_features.append("med_spend_curr")
            if "spend_per_claim" in historical_data.columns:
                med_spend_features.append("spend_per_claim")
            if "volume" in historical_data.columns:
                med_spend_features.append("volume")
            
            if med_spend_features:
                # Filter to only numeric columns that exist
                available_features = [f for f in med_spend_features if f in historical_data.columns]
                if available_features:
                    self.med_spend_model.train(historical_data, available_features)
                    self.med_spend_trained = True
                    print(f"✓ Trained med spend model on {len(available_features)} features: {available_features}")
            
            # Train denial model
            # Use denial_rate_change_pct, denial_rate_prev, denial_rate_curr, or denial_rate
            denial_features = []
            if "denial_rate_change_pct" in historical_data.columns:
                denial_features.append("denial_rate_change_pct")
            if "denial_rate_prev" in historical_data.columns:
                denial_features.append("denial_rate_prev")
            if "denial_rate_curr" in historical_data.columns:
                denial_features.append("denial_rate_curr")
            if "denial_rate" in historical_data.columns:
                denial_features.append("denial_rate")
            if "denial_count" in historical_data.columns:
                denial_features.append("denial_count")
            
            if denial_features:
                # Filter to only numeric columns that exist
                available_features = [f for f in denial_features if f in historical_data.columns]
                if available_features:
                    self.denial_model.train(historical_data, available_features)
                    self.denial_trained = True
                    print(f"✓ Trained denial model on {len(available_features)} features: {available_features}")
        except Exception as e:
            print(f"Warning: Could not train ML models: {e}")
            print("Falling back to rule-based detection")
    
    def detect_anomalies(
        self,
        data: Dict[str, Any],
        baseline: Optional[Dict[str, Any]] = None
    ) -> Dict[str, bool]:
        """Detect anomalies using ML (with rule fallback)"""
        results = {
            "anomaly_med_spend_flag": False,
            "anomaly_denial_flag": False
        }
        
        # Try ML-based detection if models are trained
        if self.med_spend_trained or self.denial_trained:
            try:
                # Convert data to DataFrame for ML
                df = pd.DataFrame([data])
                
                # Med spend anomaly
                if self.med_spend_trained:
                    predictions = self.med_spend_model.predict(df)
                    scores = self.med_spend_model.predict_anomaly_scores(df)
                    # Anomaly if prediction is -1 or score is very low
                    results["anomaly_med_spend_flag"] = (
                        predictions[0] == -1 or scores[0] < -0.5
                    )
                
                # Denial anomaly
                if self.denial_trained:
                    predictions = self.denial_model.predict(df)
                    scores = self.denial_model.predict_anomaly_scores(df)
                    results["anomaly_denial_flag"] = (
                        predictions[0] == -1 or scores[0] < -0.5
                    )
            except Exception as e:
                print(f"ML detection failed: {e}, using rule-based fallback")
                results = self._rule_based_detection(data, baseline)
        else:
            # Fallback to rule-based detection
            results = self._rule_based_detection(data, baseline)
        
        return results
    
    def _rule_based_detection(
        self,
        data: Dict[str, Any],
        baseline: Optional[Dict[str, Any]] = None
    ) -> Dict[str, bool]:
        """Rule-based anomaly detection (fallback)"""
        results = {
            "anomaly_med_spend_flag": False,
            "anomaly_denial_flag": False
        }
        
        # Med spend anomaly rules
        if "med_spend_change_pct" in data:
            if abs(data["med_spend_change_pct"]) > 20:  # >20% change
                results["anomaly_med_spend_flag"] = True
        elif "spend_per_claim" in data:
            if data.get("spend_per_claim", 0) > 500:  # High spend per claim
                results["anomaly_med_spend_flag"] = True
        
        # Denial anomaly rules
        if "denial_rate_change_pct" in data:
            if abs(data["denial_rate_change_pct"]) > 25:  # >25% change
                results["anomaly_denial_flag"] = True
        elif "denial_rate" in data:
            if data.get("denial_rate", 0) > 15:  # High denial rate
                results["anomaly_denial_flag"] = True
        
        return results

