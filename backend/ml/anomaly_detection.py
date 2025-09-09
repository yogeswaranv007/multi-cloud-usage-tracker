# backend/ml/anomaly_detection.py
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import joblib
import os
from pathlib import Path
from ..utils.logger import get_logger
from ..models.schemas import AnomalyDetectionResult, ResourceType, AlertSeverity
from ..aws.ec2_manager import ec2_manager
from ..aws.cost_explorer import cost_explorer

logger = get_logger("anomaly_detection")

class AnomalyDetector:
    """AI/ML-based anomaly detection for cloud resources and costs"""
    
    def __init__(self):
        self.models_dir = Path("models")
        self.models_dir.mkdir(exist_ok=True)
        
        # Initialize models
        self.isolation_forest = IsolationForest(
            contamination=0.1,
            random_state=42,
            n_estimators=100
        )
        
        self.dbscan = DBSCAN(eps=0.5, min_samples=5)
        self.scaler = StandardScaler()
        
        # Load pre-trained models if they exist
        self._load_models()
    
    def _load_models(self):
        """Load pre-trained models from disk"""
        try:
            if (self.models_dir / "isolation_forest.joblib").exists():
                self.isolation_forest = joblib.load(self.models_dir / "isolation_forest.joblib")
                logger.info("Loaded pre-trained Isolation Forest model")
            
            if (self.models_dir / "scaler.joblib").exists():
                self.scaler = joblib.load(self.models_dir / "scaler.joblib")
                logger.info("Loaded pre-trained StandardScaler")
                
        except Exception as e:
            logger.warning(f"Failed to load pre-trained models: {str(e)}")
    
    def _save_models(self):
        """Save trained models to disk"""
        try:
            joblib.dump(self.isolation_forest, self.models_dir / "isolation_forest.joblib")
            joblib.dump(self.scaler, self.models_dir / "scaler.joblib")
            logger.info("Saved trained models to disk")
        except Exception as e:
            logger.error(f"Failed to save models: {str(e)}")
    
    def detect_cpu_anomalies(self, instance_id: str, hours: int = 24) -> Optional[AnomalyDetectionResult]:
        """Detect anomalies in CPU utilization for a specific instance"""
        try:
            # Get CPU metrics
            cpu_metrics = ec2_manager.get_cpu_utilization(instance_id, hours)
            
            if len(cpu_metrics) < 10:  # Need sufficient data
                return None
            
            # Prepare data for anomaly detection
            data = np.array(cpu_metrics).reshape(-1, 1)
            
            # Scale the data
            data_scaled = self.scaler.fit_transform(data)
            
            # Detect anomalies using Isolation Forest
            anomaly_scores = self.isolation_forest.fit_predict(data_scaled)
            anomaly_scores_continuous = self.isolation_forest.score_samples(data_scaled)
            
            # Find the most recent data point
            current_value = cpu_metrics[-1]
            
            # Check if current value is anomalous
            is_anomaly = anomaly_scores[-1] == -1
            anomaly_score = abs(anomaly_scores_continuous[-1])
            
            # Calculate confidence based on anomaly score
            confidence = min(anomaly_score * 10, 1.0)  # Scale to 0-1
            
            # Determine severity based on anomaly score and current value
            if anomaly_score > 0.8 and current_value > 80:
                severity = AlertSeverity.CRITICAL
            elif anomaly_score > 0.6:
                severity = AlertSeverity.HIGH
            elif anomaly_score > 0.4:
                severity = AlertSeverity.MEDIUM
            else:
                severity = AlertSeverity.LOW
            
            # Calculate predicted value (simple moving average)
            window_size = min(5, len(cpu_metrics))
            predicted_value = np.mean(cpu_metrics[-window_size:])
            
            result = AnomalyDetectionResult(
                resource_id=instance_id,
                resource_type=ResourceType.EC2,
                metric_name="CPUUtilization",
                timestamp=datetime.utcnow(),
                current_value=current_value,
                predicted_value=predicted_value,
                anomaly_score=anomaly_score,
                is_anomaly=is_anomaly,
                confidence=confidence,
                severity=severity
            )
            
            if is_anomaly:
                logger.warning(f"CPU anomaly detected for instance {instance_id}: score={anomaly_score:.3f}, value={current_value:.1f}%")
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to detect CPU anomalies for {instance_id}: {str(e)}")
            return None
    
    def detect_cost_anomalies(self, days: int = 30) -> List[AnomalyDetectionResult]:
        """Detect anomalies in cost patterns"""
        try:
            # Get cost data
            cost_data = cost_explorer.get_cost_and_usage(
                datetime.utcnow() - timedelta(days=days),
                datetime.utcnow(),
                'DAILY'
            )
            
            if len(cost_data) < 10:
                return []
            
            # Group costs by date and service
            daily_costs = {}
            for record in cost_data:
                date_key = record.date.strftime('%Y-%m-%d')
                if date_key not in daily_costs:
                    daily_costs[date_key] = {}
                daily_costs[date_key][record.service] = daily_costs[date_key].get(record.service, 0) + record.cost
            
            # Convert to DataFrame for analysis
            df = pd.DataFrame.from_dict(daily_costs, orient='index')
            df = df.fillna(0)
            
            anomalies = []
            
            for service in df.columns:
                service_costs = df[service].values
                
                if len(service_costs) < 5 or np.std(service_costs) == 0:
                    continue
                
                # Prepare data for anomaly detection
                data = service_costs.reshape(-1, 1)
                data_scaled = self.scaler.fit_transform(data)
                
                # Detect anomalies
                anomaly_scores = self.isolation_forest.fit_predict(data_scaled)
                anomaly_scores_continuous = self.isolation_forest.score_samples(data_scaled)
                
                # Check recent anomalies
                for i in range(max(0, len(anomaly_scores) - 3), len(anomaly_scores)):
                    if anomaly_scores[i] == -1:  # Anomaly detected
                        anomaly_score = abs(anomaly_scores_continuous[i])
                        current_value = service_costs[i]
                        
                        # Determine severity
                        if anomaly_score > 0.8 and current_value > np.mean(service_costs) * 2:
                            severity = AlertSeverity.CRITICAL
                        elif anomaly_score > 0.6:
                            severity = AlertSeverity.HIGH
                        elif anomaly_score > 0.4:
                            severity = AlertSeverity.MEDIUM
                        else:
                            severity = AlertSeverity.LOW
                        
                        # Calculate confidence
                        confidence = min(anomaly_score * 10, 1.0)
                        
                        # Calculate predicted value
                        if i > 0:
                            predicted_value = service_costs[i-1]
                        else:
                            predicted_value = np.mean(service_costs)
                        
                        anomaly = AnomalyDetectionResult(
                            resource_id=service,
                            resource_type=ResourceType.EC2,  # Generic for cost
                            metric_name="DailyCost",
                            timestamp=datetime.utcnow() - timedelta(days=len(service_costs)-i-1),
                            current_value=current_value,
                            predicted_value=predicted_value,
                            anomaly_score=anomaly_score,
                            is_anomaly=True,
                            confidence=confidence,
                            severity=severity
                        )
                        anomalies.append(anomaly)
            
            logger.info(f"Detected {len(anomalies)} cost anomalies")
            return anomalies
            
        except Exception as e:
            logger.error(f"Failed to detect cost anomalies: {str(e)}")
            return []
    
    def detect_network_anomalies(self, instance_id: str, hours: int = 24) -> Optional[AnomalyDetectionResult]:
        """Detect anomalies in network traffic patterns"""
        try:
            # Get network metrics
            network_metrics = ec2_manager.get_network_metrics(instance_id, hours)
            
            if not network_metrics['network_in'] or not network_metrics['network_out']:
                return None
            
            # Combine network in and out for analysis
            combined_metrics = []
            for i in range(min(len(network_metrics['network_in']), len(network_metrics['network_out']))):
                combined_metrics.append(network_metrics['network_in'][i] + network_metrics['network_out'][i])
            
            if len(combined_metrics) < 10:
                return None
            
            # Prepare data for anomaly detection
            data = np.array(combined_metrics).reshape(-1, 1)
            data_scaled = self.scaler.fit_transform(data)
            
            # Detect anomalies
            anomaly_scores = self.isolation_forest.fit_predict(data_scaled)
            anomaly_scores_continuous = self.isolation_forest.score_samples(data_scaled)
            
            # Check current value
            current_value = combined_metrics[-1]
            is_anomaly = anomaly_scores[-1] == -1
            anomaly_score = abs(anomaly_scores_continuous[-1])
            
            # Calculate confidence
            confidence = min(anomaly_score * 10, 1.0)
            
            # Determine severity
            if anomaly_score > 0.8 and current_value > np.mean(combined_metrics) * 3:
                severity = AlertSeverity.CRITICAL
            elif anomaly_score > 0.6:
                severity = AlertSeverity.HIGH
            elif anomaly_score > 0.4:
                severity = AlertSeverity.MEDIUM
            else:
                severity = AlertSeverity.LOW
            
            # Calculate predicted value
            window_size = min(5, len(combined_metrics))
            predicted_value = np.mean(combined_metrics[-window_size:])
            
            result = AnomalyDetectionResult(
                resource_id=instance_id,
                resource_type=ResourceType.EC2,
                metric_name="NetworkTraffic",
                timestamp=datetime.utcnow(),
                current_value=current_value,
                predicted_value=predicted_value,
                anomaly_score=anomaly_score,
                is_anomaly=is_anomaly,
                confidence=confidence,
                severity=severity
            )
            
            if is_anomaly:
                logger.warning(f"Network anomaly detected for instance {instance_id}: score={anomaly_score:.3f}")
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to detect network anomalies for {instance_id}: {str(e)}")
            return None
    
    def detect_multi_metric_anomalies(self, instance_id: str, hours: int = 24) -> List[AnomalyDetectionResult]:
        """Detect anomalies across multiple metrics for comprehensive analysis"""
        try:
            anomalies = []
            
            # CPU anomalies
            cpu_anomaly = self.detect_cpu_anomalies(instance_id, hours)
            if cpu_anomaly:
                anomalies.append(cpu_anomaly)
            
            # Network anomalies
            network_anomaly = self.detect_network_anomalies(instance_id, hours)
            if network_anomaly:
                anomalies.append(network_anomaly)
            
            # Additional analysis: check for correlation between anomalies
            if len(anomalies) > 1:
                # If multiple metrics show anomalies, increase severity
                for anomaly in anomalies:
                    if anomaly.severity == AlertSeverity.MEDIUM:
                        anomaly.severity = AlertSeverity.HIGH
                    elif anomaly.severity == AlertSeverity.LOW:
                        anomaly.severity = AlertSeverity.MEDIUM
                
                logger.warning(f"Multiple anomalies detected for instance {instance_id}, severity increased")
            
            return anomalies
            
        except Exception as e:
            logger.error(f"Failed to detect multi-metric anomalies for {instance_id}: {str(e)}")
            return []
    
    def train_models(self, training_data: List[float]):
        """Train the anomaly detection models with historical data"""
        try:
            if len(training_data) < 50:
                logger.warning("Insufficient training data, need at least 50 data points")
                return False
            
            # Prepare training data
            data = np.array(training_data).reshape(-1, 1)
            data_scaled = self.scaler.fit_transform(data)
            
            # Train Isolation Forest
            self.isolation_forest.fit(data_scaled)
            
            # Save trained models
            self._save_models()
            
            logger.info("Successfully trained anomaly detection models")
            return True
            
        except Exception as e:
            logger.error(f"Failed to train models: {str(e)}")
            return False
    
    def get_anomaly_summary(self, hours: int = 24) -> Dict[str, Any]:
        """Get a summary of all detected anomalies"""
        try:
            # Get all instances
            instances = ec2_manager.list_instances()
            running_instances = [i for i in instances if i.state.value == 'running']
            
            total_anomalies = 0
            critical_anomalies = 0
            high_anomalies = 0
            anomaly_details = []
            
            # Check each running instance
            for instance in running_instances:
                anomalies = self.detect_multi_metric_anomalies(instance.instance_id, hours)
                
                for anomaly in anomalies:
                    total_anomalies += 1
                    
                    if anomaly.severity == AlertSeverity.CRITICAL:
                        critical_anomalies += 1
                    elif anomaly.severity == AlertSeverity.HIGH:
                        high_anomalies += 1
                    
                    anomaly_details.append({
                        'resource_id': anomaly.resource_id,
                        'metric': anomaly.metric_name,
                        'severity': anomaly.severity.value,
                        'anomaly_score': round(anomaly.anomaly_score, 3),
                        'current_value': round(anomaly.current_value, 2),
                        'confidence': round(anomaly.confidence, 3)
                    })
            
            # Check cost anomalies
            cost_anomalies = self.detect_cost_anomalies(days=hours//24)
            total_anomalies += len(cost_anomalies)
            
            for anomaly in cost_anomalies:
                if anomaly.severity == AlertSeverity.CRITICAL:
                    critical_anomalies += 1
                elif anomaly.severity == AlertSeverity.HIGH:
                    high_anomalies += 1
                
                anomaly_details.append({
                    'resource_id': anomaly.resource_id,
                    'metric': anomaly.metric_name,
                    'severity': anomaly.severity.value,
                    'anomaly_score': round(anomaly.anomaly_score, 3),
                    'current_value': round(anomaly.current_value, 2),
                    'confidence': round(anomaly.confidence, 3)
                })
            
            summary = {
                'total_anomalies': total_anomalies,
                'critical_anomalies': critical_anomalies,
                'high_anomalies': high_anomalies,
                'medium_anomalies': total_anomalies - critical_anomalies - high_anomalies,
                'anomaly_details': anomaly_details,
                'scan_timestamp': datetime.utcnow().isoformat(),
                'scan_duration_hours': hours
            }
            
            logger.info(f"Anomaly summary: {total_anomalies} total, {critical_anomalies} critical")
            return summary
            
        except Exception as e:
            logger.error(f"Failed to generate anomaly summary: {str(e)}")
            return {
                'total_anomalies': 0,
                'critical_anomalies': 0,
                'high_anomalies': 0,
                'medium_anomalies': 0,
                'anomaly_details': [],
                'error': str(e)
            }

# Global anomaly detector instance
anomaly_detector = AnomalyDetector()



