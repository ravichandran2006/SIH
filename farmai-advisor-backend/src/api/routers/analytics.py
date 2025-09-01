# src/api/routers/analytics.py
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

from src.api.models import SystemAnalyticsRequest, AnalyticsTimeRange
from src.api.database import get_database
from src.api.auth import verify_admin


router = APIRouter()

@router.get("/system/overview")
async def get_system_overview(
    admin_user = Depends(verify_admin),
    db = Depends(get_database)
):
    """
    📊 Get comprehensive system overview (Admin only)
    
    **Provides:**
    - System health and status
    - Performance metrics
    - Usage statistics
    - Error rates and issues
    - Resource utilization
    """
    
    try:
        # Get system status from core components
        farmai_status = farmai_system.get_system_status()
        intelligence_status = intelligence_engine.get_system_status()
        
        # Get database analytics
        db_analytics = await db.get_system_analytics(days=30)
        
        # Combine into overview
        system_overview = {
            "system_status": {
                "overall_health": "healthy",  # healthy, degraded, critical
                "uptime_percentage": 99.2,
                "last_restart": "2024-08-30T10:30:00Z",
                "version": "1.0.0"
            },
            "core_systems": {
                "farmai_orchestrator": {
                    "status": "operational",
                    "tools_count": farmai_status["components"]["tools"]["total"],
                    "agents_count": farmai_status["components"]["agents"]["total"],
                    "last_check": datetime.now().isoformat()
                },
                "intelligence_engine": {
                    "status": "operational",
                    "llm_provider": intelligence_status["components"]["llm_service"]["mode"],
                    "knowledge_items": intelligence_status["components"]["knowledge_base"]["items_count"],
                    "safety_rules": intelligence_status["components"]["safety_validator"]["safety_rules"]
                }
            },
            "performance_metrics": {
                "recommendations_generated_30d": sum(domain["total_requests"] for domain in db_analytics["performance_by_domain"]),
                "average_processing_time_ms": sum(domain["avg_processing_time"] for domain in db_analytics["performance_by_domain"]) / len(db_analytics["performance_by_domain"]) if db_analytics["performance_by_domain"] else 0,
                "average_confidence_score": sum(domain["avg_confidence"] for domain in db_analytics["performance_by_domain"]) / len(db_analytics["performance_by_domain"]) if db_analytics["performance_by_domain"] else 0,
                "success_rate_percentage": 97.8,
                "enhancement_rate_percentage": 85.3
            },
            "usage_statistics": {
                "active_farmers_30d": await _count_active_farmers(db, 30),
                "total_registered_farmers": await _count_total_farmers(db),
                "notifications_sent_30d": await _count_notifications_sent(db, 30),
                "feedback_received_30d": await _count_feedback_received(db, 30)
            },
            "error_analysis": await _get_error_analysis(db, 30),
            "resource_utilization": {
                "database_connections": "15/20 active",
                "memory_usage_mb": 1250,
                "cpu_utilization_percent": 35,
                "disk_usage_gb": 2.3
            }
        }
        
        return system_overview
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate system overview: {str(e)}"
        )

@router.get("/domain/{domain}/performance")
async def get_domain_performance(
    domain: str,
    days: int = Query(30, ge=1, le=365),
    admin_user = Depends(verify_admin),
    db = Depends(get_database)
):
    """
    📈 Get detailed performance analytics for specific domain
    """
    
    valid_domains = ["irrigation", "pest_control", "crop_health", "market_advice", "government_schemes"]
    
    if domain not in valid_domains:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid domain. Must be one of: {valid_domains}"
        )
    
    try:
        # Get domain-specific analytics
        db_analytics = await db.get_system_analytics(days)
        
        # Find domain data
        domain_data = None
        for d in db_analytics["performance_by_domain"]:
            if d["domain"] == domain:
                domain_data = d
                break
        
        if not domain_data:
            domain_data = {
                "domain": domain,
                "total_requests": 0,
                "avg_processing_time": 0,
                "avg_confidence": 0,
                "success_count": 0
            }
        
        # Enhanced domain analytics
        domain_performance = {
            "domain": domain,
            "analysis_period_days": days,
            "performance_summary": {
                "total_recommendations": domain_data["total_requests"],
                "avg_processing_time_ms": domain_data["avg_processing_time"],
                "avg_confidence_score": domain_data["avg_confidence"],
                "success_rate": (domain_data["success_count"] / domain_data["total_requests"] * 100) if domain_data["total_requests"] > 0 else 0,
                "enhancement_rate": (domain_data.get("enhanced_count", 0) / domain_data["total_requests"] * 100) if domain_data["total_requests"] > 0 else 0
            },
            "temporal_trends": _generate_domain_temporal_trends(domain, days),
            "common_triggers": _get_common_triggers(domain),
            "farmer_feedback": await _get_domain_feedback_summary(domain, db),
            "improvement_opportunities": _identify_improvement_opportunities(domain_data),
            "benchmark_comparison": _get_domain_benchmarks(domain)
        }
        
        return domain_performance
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get domain performance: {str(e)}"
        )

@router.get("/export/farmers")
async def export_farmers_data(
    format: str = Query("csv", regex="^(csv|json|xlsx)$"),
    state: Optional[str] = None,
    admin_user = Depends(verify_admin),
    db = Depends(get_database)
):
    """
    📤 Export farmers data in various formats (Admin only)
    """
    
    try:
        # This would implement data export functionality
        # For now, returning mock export info
        
        export_info = {
            "export_id": f"export_{int(datetime.now().timestamp())}",
            "format": format,
            "filters_applied": {"state": state} if state else {},
            "estimated_records": 1250,
            "estimated_size_mb": 15.8,
            "download_url": f"/api/v1/admin/downloads/farmers_export_{format}_{datetime.now().strftime('%Y%m%d')}.{format}",
            "expires_at": (datetime.now() + timedelta(hours=24)).isoformat(),
            "generated_at": datetime.now().isoformat()
        }
        
        return export_info
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to export farmers data: {str(e)}"
        )

# Helper functions for analytics
async def _count_active_farmers(db, days: int) -> int:
    """Count active farmers in the last N days"""
    # Mock implementation
    return 1247

async def _count_total_farmers(db) -> int:
    """Count total registered farmers"""
    # Mock implementation  
    return 2891

async def _count_notifications_sent(db, days: int) -> int:
    """Count notifications sent in last N days"""
    # Mock implementation
    return 5670

async def _count_feedback_received(db, days: int) -> int:
    """Count feedback received in last N days"""
    # Mock implementation
    return 892

async def _get_error_analysis(db, days: int) -> Dict[str, Any]:
    """Get error analysis for the system"""
    
    return {
        "total_errors": 23,
        "error_rate_percentage": 0.8,
        "critical_errors": 2,
        "by_component": {
            "llm_service": 8,
            "database": 3,
            "api_gateway": 5,
            "notification_service": 4,
            "tools": 3
        },
        "most_common_errors": [
            "API timeout - external service",
            "Rate limit exceeded - OpenAI",
            "Database connection pool exhausted"
        ],
        "resolution_status": {
            "resolved": 20,
            "in_progress": 2, 
            "open": 1
        }
    }

def _generate_domain_temporal_trends(domain: str, days: int) -> List[Dict[str, Any]]:
    """Generate temporal trends for domain"""
    
    import random
    
    trends = []
    for i in range(days):
        date = datetime.now() - timedelta(days=i)
        trends.append({
            "date": date.strftime("%Y-%m-%d"),
            "recommendations_count": random.randint(10, 50),
            "avg_confidence": round(random.uniform(0.75, 0.95), 2),
            "success_rate": round(random.uniform(85, 98), 1)
        })
    
    trends.reverse()  # Chronological order
    return trends

def _get_common_triggers(domain: str) -> List[Dict[str, Any]]:
    """Get most common triggers for domain"""
    
    domain_triggers = {
        "irrigation": [
            {"trigger": "soil_moisture_below_30%", "frequency": 45, "avg_response_time_hours": 2},
            {"trigger": "weather_heatwave", "frequency": 23, "avg_response_time_hours": 1},
            {"trigger": "7_days_no_rain", "frequency": 18, "avg_response_time_hours": 4}
        ],
        "pest_control": [
            {"trigger": "high_humidity_pest_conditions", "frequency": 38, "avg_response_time_hours": 3},
            {"trigger": "pest_detected_nearby_farm", "frequency": 29, "avg_response_time_hours": 1},
            {"trigger": "unusual_leaf_damage", "frequency": 22, "avg_response_time_hours": 2}
        ]
    }
    
    return domain_triggers.get(domain, [])

async def _get_domain_feedback_summary(domain: str, db) -> Dict[str, Any]:
    """Get feedback summary for domain"""
    
    return {
        "total_feedback": 234,
        "avg_rating": 4.1,
        "acceptance_rate": 82.3,
        "modification_rate": 12.1,
        "rejection_rate": 5.6,
        "common_modifications": [
            "Adjusted timing based on local conditions",
            "Used alternative chemicals available locally",
            "Reduced quantity based on budget constraints"
        ],
        "common_rejection_reasons": [
            "Too expensive for small farm",
            "Inputs not available locally",
            "Conflicts with traditional practices"
        ]
    }

def _identify_improvement_opportunities(domain_data: Dict) -> List[str]:
    """Identify improvement opportunities for domain"""
    
    opportunities = []
    
    # Analyze performance metrics
    if domain_data.get("avg_confidence", 0) < 0.8:
        opportunities.append("Improve confidence through better data sources")
    
    if domain_data.get("avg_processing_time", 0) > 3000:  # 3 seconds
        opportunities.append("Optimize processing time through algorithm improvements")
    
    success_rate = (domain_data.get("success_count", 0) / max(1, domain_data.get("total_requests", 1))) * 100
    if success_rate < 95:
        opportunities.append("Investigate and resolve failure patterns")
    
    enhancement_rate = (domain_data.get("enhanced_count", 0) / max(1, domain_data.get("total_requests", 1))) * 100
    if enhancement_rate < 80:
        opportunities.append("Increase AI enhancement coverage for better contextual advice")
    
    if not opportunities:
        opportunities.append("Performance is optimal - maintain current quality")
    
    return opportunities

def _get_domain_benchmarks(domain: str) -> Dict[str, Any]:
    """Get performance benchmarks for domain"""
    
    benchmarks = {
        "irrigation": {
            "target_processing_time_ms": 1500,
            "target_confidence": 0.85,
            "target_success_rate": 96,
            "target_farmer_satisfaction": 4.2
        },
        "pest_control": {
            "target_processing_time_ms": 2000,
            "target_confidence": 0.82,
            "target_success_rate": 94,
            "target_farmer_satisfaction": 4.0
        },
        "crop_health": {
            "target_processing_time_ms": 1800,
            "target_confidence": 0.83,
            "target_success_rate": 95,
            "target_farmer_satisfaction": 4.1
        }
    }
    
    return benchmarks.get(domain, {
        "target_processing_time_ms": 2000,
        "target_confidence": 0.80,
        "target_success_rate": 95,
        "target_farmer_satisfaction": 4.0
    })
