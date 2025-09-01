'''
 Farmers Router  
Farmer profile management endpoints
'''

from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta
from typing import Dict, Any

router = APIRouter()

# src/api/routers/farmers.py




from src.api.models import (
    FarmerProfile, FarmerProfileCreate, FarmerProfileUpdate, 
    StatusResponse, AnalyticsTimeRange
)
from src.api.database import get_database
from src.api.auth import get_current_farmer, verify_admin

router = APIRouter()

@router.post("/register", response_model=FarmerProfile, status_code=status.HTTP_201_CREATED)
async def register_farmer(
    farmer_data: FarmerProfileCreate,
    db = Depends(get_database)
):
    """
    ðŸ‘¨â€ðŸŒ¾ Register new farmer in the system
    
    **Creates:**
    - Complete farmer profile
    - Initial preferences setup
    - Historical data structure
    - Notification preferences
    """
    
    try:
        # Check if farmer already exists
        existing_farmer = await db.get_farmer_profile(farmer_data.phone_number)
        if existing_farmer:
            raise HTTPException(
                status_code=400,
                detail=f"Farmer already registered with phone number: {farmer_data.phone_number}"
            )
        
        # Calculate profile completeness
        profile_completeness = _calculate_profile_completeness(farmer_data.dict())
        
        # Create farmer profile
        farmer_profile = {
            "farmer_id": farmer_data.phone_number,
            "name": farmer_data.name,
            "location": farmer_data.location.dict(),
            "farm_details": farmer_data.farm_details.dict(),
            "preferences": farmer_data.preferences.dict(),
            "historical_data": {
                "irrigation_events": [],
                "pest_issues": [],
                "fertilizer_applications": [],
                "market_transactions": [],
                "schemes_applied": [],
                "response_rate": 0.0,
                "satisfaction_score": 75.0  # Default satisfaction
            },
            "current_season": _determine_current_season(),
            "profile_completeness": profile_completeness,
            "registration_source": "api",
            "status": "active"
        }
        
        # Store in database
        created_profile = await db.create_farmer_profile(farmer_profile)
        
        # Send welcome notification
        await _send_welcome_notification(farmer_data.phone_number, farmer_data.name, farmer_data.preferences.language)
        
        return FarmerProfile(**created_profile)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to register farmer: {str(e)}"
        )

@router.get("/profile/{farmer_id}", response_model=FarmerProfile)
async def get_farmer_profile(
    farmer_id: str,
    current_farmer = Depends(get_current_farmer),
    db = Depends(get_database)
):
    """ðŸ“Š Get farmer profile information"""
    
    # Verify farmer can access this profile
    if current_farmer["farmer_id"] != farmer_id and not current_farmer.get("is_admin", False):
        raise HTTPException(status_code=403, detail="Access denied")
    
    try:
        farmer_profile = await db.get_farmer_profile(farmer_id)
        if not farmer_profile:
            raise HTTPException(status_code=404, detail="Farmer not found")
        
        return FarmerProfile(**farmer_profile)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve farmer profile: {str(e)}"
        )

@router.put("/profile/{farmer_id}", response_model=FarmerProfile)
async def update_farmer_profile(
    farmer_id: str,
    updates: FarmerProfileUpdate,
    current_farmer = Depends(get_current_farmer),
    db = Depends(get_database)
):
    """âœï¸ Update farmer profile information"""
    
    # Verify farmer can update this profile
    if current_farmer["farmer_id"] != farmer_id:
        raise HTTPException(status_code=403, detail="Can only update own profile")
    
    try:
        # Get current profile
        current_profile = await db.get_farmer_profile(farmer_id)
        if not current_profile:
            raise HTTPException(status_code=404, detail="Farmer not found")
        
        # Prepare updates
        update_data = {}
        if updates.name:
            update_data["name"] = updates.name
        if updates.location:
            update_data["location"] = updates.location.dict()
        if updates.farm_details:
            update_data["farm_details"] = updates.farm_details.dict()
        if updates.preferences:
            update_data["preferences"] = updates.preferences.dict()
        
        # Recalculate profile completeness
        updated_profile = {**current_profile, **update_data}
        update_data["profile_completeness"] = _calculate_profile_completeness(updated_profile)
        
        # Update in database
        success = await db.update_farmer_profile(farmer_id, update_data)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update profile")
        
        # Get updated profile
        updated_profile = await db.get_farmer_profile(farmer_id)
        return FarmerProfile(**updated_profile)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update farmer profile: {str(e)}"
        )

@router.get("/analytics/{farmer_id}")
async def get_farmer_analytics(
    farmer_id: str,
    time_range: AnalyticsTimeRange = AnalyticsTimeRange.LAST_30_DAYS,
    current_farmer = Depends(get_current_farmer),
    db = Depends(get_database)
):
    """
    ðŸ“ˆ Get comprehensive farmer analytics
    
    **Analytics Include:**
    - Recommendation acceptance rates
    - Implementation success metrics
    - Financial impact tracking
    - Seasonal performance trends
    - Satisfaction scores
    """
    
    # Verify access
    if current_farmer["farmer_id"] != farmer_id and not current_farmer.get("is_admin", False):
        raise HTTPException(status_code=403, detail="Access denied")
    
    try:
        # Get recommendations history
        recommendations = await db.get_farmer_recommendations(farmer_id, limit=100)
        
        # Filter by time range
        time_filtered_recs = _filter_by_time_range(recommendations, time_range)
        
        # Calculate analytics
        analytics = {
            "farmer_id": farmer_id,
            "time_range": time_range.value,
            "summary": {
                "total_recommendations": len(time_filtered_recs),
                "domains_covered": len(set(rec.get("domain") for rec in time_filtered_recs)),
                "avg_confidence": _calculate_average(time_filtered_recs, "confidence"),
                "avg_safety_score": _calculate_average(time_filtered_recs, "safety_score")
            },
            "by_domain": _analyze_by_domain(time_filtered_recs),
            "by_priority": _analyze_by_priority(time_filtered_recs),
            "temporal_trends": _analyze_temporal_trends(time_filtered_recs),
            "implementation_success": await _calculate_implementation_success(farmer_id, db),
            "financial_impact": await _calculate_financial_impact(farmer_id, time_range, db),
            "satisfaction_metrics": await _get_satisfaction_metrics(farmer_id, db),
            "generated_at": datetime.now().isoformat()
        }
        
        return analytics
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate farmer analytics: {str(e)}"
        )

@router.get("/search")
async def search_farmers(
    state: Optional[str] = None,
    district: Optional[str] = None,
    crop: Optional[str] = None,
    farmer_category: Optional[str] = None,
    limit: int = Query(50, le=100),
    admin_user = Depends(verify_admin),
    db = Depends(get_database)
):
    """
    ðŸ” Search farmers by various criteria (Admin only)
    """
    
    try:
        # This would implement farmer search logic
        # For now, returning mock search results
        
        mock_farmers = [
            {
                "farmer_id": f"farmer_{i}",
                "name": f"Farmer {i}",
                "location": {"state": state or "Karnataka", "district": district or "Bangalore"},
                "primary_crop": crop or "rice",
                "total_land_ha": 2.5,
                "registration_date": "2024-08-01"
            }
            for i in range(min(10, limit))
        ]
        
        return {
            "farmers": mock_farmers,
            "total_count": len(mock_farmers),
            "search_criteria": {
                "state": state,
                "district": district, 
                "crop": crop,
                "farmer_category": farmer_category
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Farmer search failed: {str(e)}"
        )

def _calculate_profile_completeness(profile_data: Dict) -> float:
    """Calculate profile completeness percentage"""
    
    required_fields = [
        "name", "location.state", "location.district", 
        "farm_details.primary_crop", "farm_details.total_land_ha",
        "farm_details.soil_type", "preferences.language"
    ]
    
    completed_fields = 0
    
    for field_path in required_fields:
        parts = field_path.split('.')
        current = profile_data
        
        try:
            for part in parts:
                current = current[part]
            if current:  # Field exists and is not empty
                completed_fields += 1
        except (KeyError, TypeError):
            pass  # Field missing
    
    return round(completed_fields / len(required_fields), 2)

def _determine_current_season() -> str:
    """Determine current agricultural season"""
    
    month = datetime.now().month
    
    if month in [6, 7, 8, 9]:
        return "kharif"
    elif month in [10, 11, 12, 1, 2, 3]:
        return "rabi"
    else:
        return "summer"

async def _send_welcome_notification(phone_number: str, farmer_name: str, language: str):
    """Send welcome notification to new farmer"""
    
    welcome_messages = {
        "english": f"Welcome to FarmAI {farmer_name}! Get intelligent farming advice tailored for your farm. Reply HELP for assistance.",
        "hindi": f"FarmAI à¤®à¥‡à¤‚ à¤†à¤ªà¤•à¤¾ à¤¸à¥à¤µà¤¾à¤—à¤¤ à¤¹à¥ˆ {farmer_name}! à¤…à¤ªà¤¨à¥‡ à¤–à¥‡à¤¤ à¤•à¥‡ à¤²à¤¿à¤ à¤¬à¥à¤¦à¥à¤§à¤¿à¤®à¤¾à¤¨ à¤¸à¤²à¤¾à¤¹ à¤ªà¥à¤°à¤¾à¤ªà¥à¤¤ à¤•à¤°à¥‡à¤‚à¥¤ à¤¸à¤¹à¤¾à¤¯à¤¤à¤¾ à¤•à¥‡ à¤²à¤¿à¤ HELP à¤­à¥‡à¤œà¥‡à¤‚à¥¤",
        "tamil": f"FarmAI-à®¯à®¿à®²à¯ à®‰à®™à¯à®•à®³à¯ˆ à®µà®°à®µà¯‡à®±à¯à®•à®¿à®±à¯‹à®®à¯ {farmer_name}! à®‰à®™à¯à®•à®³à¯ à®ªà®£à¯à®£à¯ˆà®•à¯à®•à®¾à®© à®ªà¯à®¤à¯à®¤à®¿à®šà®¾à®²à®¿à®¤à¯à®¤à®©à®®à®¾à®© à®†à®²à¯‹à®šà®©à¯ˆà®•à®³à¯ˆà®ªà¯ à®ªà¯†à®±à¯à®™à¯à®•à®³à¯à¥¤"
    }
    
    message = welcome_messages.get(language, welcome_messages["english"])
    
    # This would send via SMS/WhatsApp - simplified for now
    print(f"ðŸ“± Welcome notification sent to {phone_number}: {message[:50]}...")

def _filter_by_time_range(recommendations: List[Dict], time_range: AnalyticsTimeRange) -> List[Dict]:
    """Filter recommendations by time range"""
    
    now = datetime.now()
    
    if time_range == AnalyticsTimeRange.LAST_7_DAYS:
        cutoff = now - timedelta(days=7)
    elif time_range == AnalyticsTimeRange.LAST_30_DAYS:
        cutoff = now - timedelta(days=30)
    elif time_range == AnalyticsTimeRange.LAST_90_DAYS:
        cutoff = now - timedelta(days=90)
    else:  # CURRENT_SEASON
        cutoff = now - timedelta(days=120)  # Approximate season length
    
    filtered = []
    for rec in recommendations:
        try:
            rec_date = datetime.fromisoformat(rec.get("generated_at", ""))
            if rec_date >= cutoff:
                filtered.append(rec)
        except:
            pass  # Skip invalid dates
    
    return filtered

def _calculate_average(recommendations: List[Dict], field: str) -> float:
    """Calculate average of a numeric field"""
    
    values = [rec.get(field, 0) for rec in recommendations if rec.get(field) is not None]
    return round(sum(values) / len(values), 2) if values else 0.0

def _analyze_by_domain(recommendations: List[Dict]) -> Dict[str, Any]:
    """Analyze recommendations by domain"""
    
    domain_stats = {}
    
    for rec in recommendations:
        domain = rec.get("domain", "unknown")
        if domain not in domain_stats:
            domain_stats[domain] = {
                "count": 0,
                "avg_confidence": 0.0,
                "priorities": {"URGENT": 0, "HIGH": 0, "MEDIUM": 0, "INFO": 0}
            }
        
        domain_stats[domain]["count"] += 1
        domain_stats[domain]["priorities"][rec.get("priority", "INFO")] += 1
    
    # Calculate averages
    for domain, stats in domain_stats.items():
        domain_recs = [r for r in recommendations if r.get("domain") == domain]
        stats["avg_confidence"] = _calculate_average(domain_recs, "confidence")
    
    return domain_stats

def _analyze_by_priority(recommendations: List[Dict]) -> Dict[str, int]:
    """Analyze recommendations by priority level"""
    
    priority_counts = {"URGENT": 0, "HIGH": 0, "MEDIUM": 0, "INFO": 0}
    
    for rec in recommendations:
        priority = rec.get("priority", "INFO")
        priority_counts[priority] += 1
    
    return priority_counts

def _analyze_temporal_trends(recommendations: List[Dict]) -> List[Dict[str, Any]]:
    """Analyze temporal trends in recommendations"""
    
    # Group by day
    daily_counts = {}
    
    for rec in recommendations:
        try:
            rec_date = datetime.fromisoformat(rec.get("generated_at", "")).date()
            date_str = rec_date.isoformat()
            
            if date_str not in daily_counts:
                daily_counts[date_str] = {
                    "date": date_str,
                    "count": 0,
                    "domains": set(),
                    "avg_confidence": []
                }
            
            daily_counts[date_str]["count"] += 1
            daily_counts[date_str]["domains"].add(rec.get("domain", "unknown"))
            daily_counts[date_str]["avg_confidence"].append(rec.get("confidence", 0.8))
            
        except:
            pass  # Skip invalid dates
    
    # Convert to list and calculate averages
    trends = []
    for date_str, data in sorted(daily_counts.items()):
        trends.append({
            "date": date_str,
            "recommendations_count": data["count"],
            "unique_domains": len(data["domains"]),
            "avg_confidence": round(sum(data["avg_confidence"]) / len(data["avg_confidence"]), 2) if data["avg_confidence"] else 0.0
        })
    
    return trends

async def _calculate_implementation_success(farmer_id: str, db) -> Dict[str, Any]:
    """Calculate implementation success metrics based on feedback"""
    
    # This would query feedback data - simplified for now
    mock_implementation_data = {
        "total_feedback_received": 45,
        "implementation_rate": 78.5,  # Percentage
        "success_rate": 85.2,  # Percentage of implemented recommendations that succeeded
        "feedback_breakdown": {
            "accepted": 35,
            "modified": 8,
            "rejected": 2,
            "ignored": 0
        },
        "avg_rating": 4.2,  # Out of 5
        "most_successful_domain": "irrigation",
        "improvement_areas": ["cost_considerations", "timing_optimization"]
    }
    
    return mock_implementation_data

async def _calculate_financial_impact(farmer_id: str, time_range: AnalyticsTimeRange, db) -> Dict[str, Any]:
    """Calculate financial impact of recommendations"""
    
    # This would calculate actual financial impact - simplified for now
    mock_financial_impact = {
        "estimated_savings": 15000,  # INR saved through recommendations
        "estimated_additional_income": 25000,  # INR additional income
        "total_financial_benefit": 40000,
        "cost_of_implementation": 8000,
        "net_benefit": 32000,
        "roi_percentage": 400,  # Return on investment
        "breakdown_by_domain": {
            "irrigation": {"savings": 8000, "income": 5000},
            "pest_control": {"savings": 4000, "income": 8000},
            "crop_health": {"savings": 3000, "income": 7000},
            "market_advice": {"savings": 0, "income": 5000}
        }
    }
    
    return mock_financial_impact

async def _get_satisfaction_metrics(farmer_id: str, db) -> Dict[str, Any]:
    """Get farmer satisfaction metrics"""
    
    mock_satisfaction = {
        "overall_satisfaction": 4.3,  # Out of 5
        "recommendation_quality": 4.2,
        "timeliness": 4.5,
        "implementation_ease": 3.9,
        "result_effectiveness": 4.1,
        "satisfaction_trend": "improving",  # improving, stable, declining
        "nps_score": 8.2,  # Net Promoter Score out of 10
        "testimonial": "FarmAI recommendations have helped me increase my yield by 20% this season!"
    }
    
    return mock_satisfaction

