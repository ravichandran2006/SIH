# src/tools/logging_tool.py
import os
from src.core.base_tool import BaseTool
import random
from typing import List, Dict, Any Dict, Any
from datetime import datetime
import json
import logging

class LoggingTool(BaseTool):
    def __init__(self):
        super().__init__("LoggingTool")
        self.required_params = ["event_type", "event_data"]
        self.optional_params = ["user_id", "session_id", "severity", "metadata"]
        self.use_mock_data = os.getenv("USE_MOCK_DATA", "true").lower() == "true"
        self.elasticsearch_url = os.getenv("ELASTICSEARCH_URL")
        
    async def _fetch_real_data(self, event_type: str, event_data: Dict, **kwargs) -> Dict[str, Any]:
        """
        Comprehensive system logging with dual mode: Real services + Mock logging
        """
        
        # 🎯 MOCK DATA MODE (Development/Testing)
        if self.use_mock_data:
            return await self._handle_mock_logging(event_type, event_data, **kwargs)
        
        # 💰 REAL LOGGING MODE (Production)
        try:
            # Primary: ELK Stack (Elasticsearch, Logstash, Kibana)
            if self.elasticsearch_url:
                return await self._log_to_elasticsearch(event_type, event_data, **kwargs)
            
            # Secondary: CloudWatch Logs (AWS)
            aws_log_group = os.getenv("AWS_CLOUDWATCH_LOG_GROUP")
            if aws_log_group:
                return await self._log_to_cloudwatch(event_type, event_data, **kwargs)
            
            # Tertiary: File-based logging
            return await self._log_to_file(event_type, event_data, **kwargs)
            
        except Exception as e:
            # Always fallback to basic file logging
            return await self._log_to_file(event_type, event_data, **kwargs)
    
    async def _handle_mock_logging(self, event_type: str, event_data: Dict, **kwargs) -> Dict[str, Any]:
        """🎯 COMPREHENSIVE MOCK LOGGING SYSTEM"""
        
        # Create mock logs directory
        mock_dir = os.path.join(os.getcwd(), "logs", "mock_logs")
        os.makedirs(mock_dir, exist_ok=True)
        
        log_entry = {
            "log_id": f"mock_log_{int(datetime.now().timestamp())}",
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "event_data": event_data,
            "severity": kwargs.get("severity", self._determine_severity(event_type)),
            "user_id": kwargs.get("user_id"),
            "session_id": kwargs.get("session_id"),
            "ip_address": kwargs.get("ip_address", "127.0.0.1"),
            "system_metrics": {
                "cpu_usage": f"{random.randint(20, 80)}%",
                "memory_usage": f"{random.randint(40, 90)}%",
                "disk_usage": f"{random.randint(30, 70)}%",
                "response_time_ms": kwargs.get("response_time", random.randint(100, 2000))
            },
            "metadata": kwargs.get("metadata", {}),
            "mock_analytics": {
                "event_frequency": random.randint(1, 50),
                "success_rate": round(random.uniform(0.85, 0.98), 3),
                "average_processing_time": f"{random.randint(150, 800)}ms",
                "related_events_count": random.randint(0, 10)
            }
        }
        
        # Store in daily log file
        log_date = datetime.now().strftime("%Y-%m-%d")
        log_file = os.path.join(mock_dir, f"farm_advisor_{log_date}.json")
        
        # Append to daily log
        try:
            with open(log_file, 'r') as f:
                daily_logs = json.load(f)
        except FileNotFoundError:
            daily_logs = {"logs": [], "summary": {}}
        
        daily_logs["logs"].append(log_entry)
        daily_logs["summary"] = self._calculate_daily_summary(daily_logs["logs"])
        
        with open(log_file, 'w') as f:
            json.dump(daily_logs, f, indent=2)
        
        # Also log to console for immediate visibility
        self._log_to_console(log_entry)
        
        return {
            "logged": True,
            "log_id": log_entry["log_id"],
            "severity": log_entry["severity"],
            "stored_at": log_entry["timestamp"],
            "log_file": log_file,
            "mock_insights": log_entry["mock_analytics"],
            "data_source": "mock_logging",
            "note": "📝 MOCK LOGGING - Switch to real logging by setting USE_MOCK_DATA=false"
        }
    
    async def _log_to_elasticsearch(self, event_type: str, event_data: Dict, **kwargs) -> Dict[str, Any]:
        """Log to Elasticsearch (Production)"""
        
        try:
            from elasticsearch import AsyncElasticsearch
            
            es = AsyncElasticsearch([self.elasticsearch_url])
            
            log_document = {
                "timestamp": datetime.now().isoformat(),
                "event_type": event_type,
                "event_data": event_data,
                "severity": kwargs.get("severity", self._determine_severity(event_type)),
                "user_id": kwargs.get("user_id"),
                "session_id": kwargs.get("session_id"),
                "metadata": kwargs.get("metadata", {}),
                "system_info": {
                    "service": "farmai_advisor",
                    "version": os.getenv("APP_VERSION", "1.0.0"),
                    "environment": os.getenv("ENVIRONMENT", "production")
                }
            }
            
            # Index the document
            response = await es.index(
                index="farm-advisor-logs",
                document=log_document
            )
            
            await es.close()
            
            return {
                "logged": True,
                "log_id": response["_id"],
                "elasticsearch_index": "farm-advisor-logs",
                "data_source": "elasticsearch"
            }
            
        except Exception as e:
            raise Exception(f"Elasticsearch logging failed: {str(e)}")
    
    async def _log_to_cloudwatch(self, event_type: str, event_data: Dict, **kwargs) -> Dict[str, Any]:
        """Log to AWS CloudWatch (Production)"""
        
        try:
            import boto3
            
            cloudwatch = boto3.client('logs')
            log_group = os.getenv("AWS_CLOUDWATCH_LOG_GROUP")
            log_stream = f"farmai-{datetime.now().strftime('%Y-%m-%d')}"
            
            # Create log stream if it doesn't exist
            try:
                cloudwatch.create_log_stream(
                    logGroupName=log_group,
                    logStreamName=log_stream
                )
            except:
                pass  # Stream might already exist
            
            log_message = {
                "timestamp": datetime.now().isoformat(),
                "event_type": event_type,
                "event_data": event_data,
                "severity": kwargs.get("severity", self._determine_severity(event_type)),
                "metadata": kwargs.get("metadata", {})
            }
            
            response = cloudwatch.put_log_events(
                logGroupName=log_group,
                logStreamName=log_stream,
                logEvents=[
                    {
                        'timestamp': int(datetime.now().timestamp() * 1000),
                        'message': json.dumps(log_message)
                    }
                ]
            )
            
            return {
                "logged": True,
                "log_group": log_group,
                "log_stream": log_stream,
                "sequence_token": response.get("nextSequenceToken"),
                "data_source": "cloudwatch"
            }
            
        except Exception as e:
            raise Exception(f"CloudWatch logging failed: {str(e)}")
    
    async def _log_to_file(self, event_type: str, event_data: Dict, **kwargs) -> Dict[str, Any]:
        """Fallback file-based logging"""
        
        logs_dir = os.path.join(os.getcwd(), "logs", "production")
        os.makedirs(logs_dir, exist_ok=True)
        
        log_file = os.path.join(logs_dir, f"farmai_{datetime.now().strftime('%Y-%m-%d')}.log")
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "event_data": event_data,
            "severity": kwargs.get("severity", self._determine_severity(event_type)),
            "user_id": kwargs.get("user_id"),
            "session_id": kwargs.get("session_id"),
            "metadata": kwargs.get("metadata", {})
        }
        
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + "\n")
        
        return {
            "logged": True,
            "log_file": log_file,
            "data_source": "file_logging"
        }
    
    def _determine_severity(self, event_type: str) -> str:
        """Determine log severity based on event type"""
        
        severity_map = {
            "error": "ERROR",
            "exception": "ERROR",
            "failed": "ERROR",
            "warning": "WARN",
            "recommendation_generated": "INFO",
            "user_action": "INFO",
            "system_startup": "INFO",
            "performance": "DEBUG",
            "api_call": "DEBUG"
        }
        
        for keyword, severity in severity_map.items():
            if keyword in event_type.lower():
                return severity
        
        return "INFO"  # Default severity
    
    def _calculate_daily_summary(self, logs: List) -> Dict[str, Any]:
        """Calculate daily log summary for mock data"""
        
        if not logs:
            return {}
        
        severity_counts = {}
        event_type_counts = {}
        errors = []
        
        for log in logs:
            # Count by severity
            severity = log.get("severity", "INFO")
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            # Count by event type
            event_type = log.get("event_type", "unknown")
            event_type_counts[event_type] = event_type_counts.get(event_type, 0) + 1
            
            # Collect errors
            if severity == "ERROR":
                errors.append({
                    "timestamp": log.get("timestamp"),
                    "event_type": event_type,
                    "error": log.get("event_data", {}).get("error", "Unknown error")
                })
        
        return {
            "total_logs": len(logs),
            "severity_distribution": severity_counts,
            "top_event_types": sorted(event_type_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            "error_count": severity_counts.get("ERROR", 0),
            "warning_count": severity_counts.get("WARN", 0),
            "recent_errors": errors[-5:],  # Last 5 errors
            "system_health": "healthy" if severity_counts.get("ERROR", 0) < 10 else "needs_attention"
        }
    
    def _log_to_console(self, log_entry: Dict):
        """Log to console for development visibility"""
        
        severity_colors = {
            "ERROR": "\033[91m",  # Red
            "WARN": "\033[93m",   # Yellow
            "INFO": "\033[92m",   # Green
            "DEBUG": "\033[94m"   # Blue
        }
        
        reset_color = "\033[0m"
        severity = log_entry.get("severity", "INFO")
        color = severity_colors.get(severity, "")
        
        print(f"{color}[{log_entry['timestamp']}] {severity}: {log_entry['event_type']}{reset_color}")
        print(f"  Data: {json.dumps(log_entry['event_data'], indent=2)}")
        if log_entry.get("mock_analytics"):
            print(f"  📊 Mock Analytics: {log_entry['mock_analytics']}")
    
    def _validate_response(self, data: Dict) -> bool:
        return "logged" in data and isinstance(data["logged"], bool)
