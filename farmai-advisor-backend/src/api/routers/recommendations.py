from typing import Optional,  Optional

# src/api/routers/recommendations.py
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from typing import Optional,  Optional,  List, Dict, Any
from datetime import datetime

from src.api.models import (
    RecommendationRequest, RecommendationResponse, RecommendationBatch,
    FeedbackSubmission, FeedbackResponse
)
from src.api.database import get_database
from src.core.agent_base import FarmerContext


router = APIRouter()

@router.post("/generate", response_model=RecommendationBatch)
async def generate_recommendations(
    request: RecommendationRequest,
    background_tasks: BackgroundTasks,
    db = Depends(get_database)
):
    """
    🤖 Generate intelligent agricultural recommendations
    
    **Process:**
    1. Evaluate triggers against realtime data
    2. Activate relevant domain agents  
    3. Apply hybrid AI reasoning (Rules + LLM + Knowledge)
    4. Validate safety and compliance
    5. Format for farmer delivery
    
    **Features:**
    - Real-time processing (<10 seconds)
    - Multi-domain recommendations
    - Safety-first validation
    - Contextual AI enhancement
    - Automatic notifications
    """
    
    try:
        # Get farmer profile
        farmer_profile = await db.get_farmer_profile(request.farmer_id)
        if not farmer_profile:
            raise HTTPException(
                status_code=404,
                detail=f"Farmer profile not found: {request.farmer_id}"
            )
        
        # Convert to FarmerContext
        farmer_context = FarmerContext(
            farmer_id=farmer_profile["farmer_id"],
            name=farmer_profile["name"],
            location=farmer_profile["location"],
            farm_details=farmer_profile["farm_details"],
            preferences=farmer_profile["preferences"],
            historical_data=farmer_profile.get("historical_data", {}),
            current_season=farmer_profile.get("current_season", "kharif"),
            profile_completeness=farmer_profile.get("profile_completeness", 0.8),
            last_interaction=datetime.now()
        )
        
        # Generate agent recommendations
        agent_recommendations = await farmai_system.process_farmer_request(
            farmer_context, request.realtime_data
        )
        
        if not agent_recommendations:
            return RecommendationBatch(
                farmer_id=request.farmer_id,
                total_recommendations=0,
                recommendations=[],
                processing_summary={"message": "No recommendations needed at this time"}
            )
        
        # Apply intelligence enhancement to each recommendation
        enhanced_recommendations = []
        
        for agent_rec in agent_recommendations:
            # Create intelligence request
            from src.intelligence.recommendation_engine import IntelligenceRequest
            
            intel_request = IntelligenceRequest(
                agent_recommendation=agent_rec,
                farmer_context=farmer_context.__dict__,
                domain=agent_rec["domain"],
                triggers=request.force_triggers or agent_rec.get("triggers", []),
                processing_mode=request.processing_mode
            )
            
            # Apply intelligence enhancement
            intel_response = await intelligence_engine.enhance_recommendation(intel_request)
            
            # Convert to API response format
            enhanced_rec = RecommendationResponse(
                recommendation_id=intel_response.enhanced_recommendation["recommendation_id"],
                farmer_id=request.farmer_id,
                domain=intel_response.enhanced_recommendation["domain"],
                priority=intel_response.enhanced_recommendation["priority"],
                title=intel_response.enhanced_recommendation["title"],
                detailed_guidance=intel_response.enhanced_recommendation["detailed_guidance"],
                confidence=intel_response.confidence_score,
                estimated_impact=intel_response.enhanced_recommendation["estimated_impact"],
                implementation_timeline=intel_response.enhanced_recommendation.get("implementation_timeline", {}),
                cost_estimate=intel_response.enhanced_recommendation.get("cost_estimate", {}),
                success_metrics=intel_response.enhanced_recommendation.get("success_metrics", []),
                generated_at=datetime.fromisoformat(intel_response.enhanced_recommendation["generated_at"]),
                expires_at=datetime.fromisoformat(intel_response.enhanced_recommendation["expires_at"]) if intel_response.enhanced_recommendation.get("expires_at") else None,
                intelligence_metadata=intel_response.intelligence_metadata,
                safety_score=intel_response.safety_score,
                reasoning_path=intel_response.reasoning_path,
                grounding_sources=intel_response.grounding_sources
            )
            
            enhanced_recommendations.append(enhanced_rec)
            
            # Store in database
            background_tasks.add_task(
                db.store_recommendation, 
                intel_response.enhanced_recommendation
            )
            
            # Log performance metrics
            background_tasks.add_task(
                db.log_performance_metric,
                {
                    "farmer_id": request.farmer_id,
                    "domain": agent_rec["domain"],
                    "processing_time_ms": intel_response.processing_time_ms,
                    "confidence_score": intel_response.confidence_score,
                    "safety_score": intel_response.safety_score,
                    "enhancement_applied": intel_response.enhancement_applied
                }
            )
        
        # Create batch response
        batch_response = RecommendationBatch(
            farmer_id=request.farmer_id,
            total_recommendations=len(enhanced_recommendations),
            recommendations=enhanced_recommendations,
            processing_summary={
                "domains_activated": list(set(rec.domain for rec in enhanced_recommendations)),
                "high_priority_count": len([r for r in enhanced_recommendations if r.priority in ["URGENT", "HIGH"]]),
                "intelligence_enhanced": len([r for r in enhanced_recommendations if r.intelligence_metadata.get("components_used", {}).get("llm_enhancement", False)]),
                "safety_validated": len([r for r in enhanced_recommendations if r.safety_score >= 0.8]),
                "average_confidence": sum(rec.confidence for rec in enhanced_recommendations) / len(enhanced_recommendations) if enhanced_recommendations else 0
            }
        )
        
        return batch_response
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate recommendations: {str(e)}"
        )

@router.get("/farmer/{farmer_id}", response_model=List[RecommendationResponse])
async def get_farmer_recommendations(
    farmer_id: str,
    limit: int = 10,
    domain: Optional[str] = None,
    priority: Optional[str] = None,
    db = Depends(get_database)
):
    """
    📊 Get farmer's recommendation history with filtering options
    """
    
    try:
        recommendations = await db.get_farmer_recommendations(farmer_id, limit)
        
        # Apply filters
        if domain:
            recommendations = [r for r in recommendations if r.get("domain") == domain]
        
        if priority:
            recommendations = [r for r in recommendations if r.get("priority") == priority]
        
        # Convert to response models
        response_recommendations = []
        for rec in recommendations:
            response_rec = RecommendationResponse(
                recommendation_id=rec["recommendation_id"],
                farmer_id=rec["farmer_id"],
                domain=rec["domain"],
                priority=rec["priority"],
                title=rec["title"],
                detailed_guidance=rec["detailed_guidance"],
                confidence=rec["confidence"],
                estimated_impact=rec["estimated_impact"],
                implementation_timeline=rec.get("implementation_timeline", {}),
                cost_estimate=rec.get("cost_estimate", {}),
                success_metrics=rec.get("success_metrics", []),
                generated_at=datetime.fromisoformat(rec["generated_at"]),
                expires_at=datetime.fromisoformat(rec["expires_at"]) if rec.get("expires_at") else None,
                intelligence_metadata=rec.get("intelligence_metadata", {}),
                safety_score=rec.get("safety_score", 0.8),
                reasoning_path=rec.get("reasoning_path", []),
                grounding_sources=rec.get("grounding_sources", [])
            )
            response_recommendations.append(response_rec)
        
        return response_recommendations
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve recommendations: {str(e)}"
        )

@router.post("/feedback", response_model=FeedbackResponse)
async def submit_recommendation_feedback(
    feedback: FeedbackSubmission,
    background_tasks: BackgroundTasks,
    db = Depends(get_database)
):
    """
    📝 Submit feedback for a recommendation
    
    **Feedback Actions:**
    - `accepted`: Farmer implemented the recommendation as suggested
    - `modified`: Farmer implemented with modifications
    - `rejected`: Farmer decided not to implement
    - `ignored`: No action taken by farmer
    
    **Learning:** System learns from feedback to improve future recommendations
    """
    
    try:
        # Submit feedback through system
        feedback_result = await farmai_system.submit_feedback(
            farmer_id=feedback.farmer_id,
            recommendation_id=feedback.recommendation_id,
            feedback_action=feedback.feedback_action.value,
            rating=feedback.rating,
            notes=feedback.notes
        )
        
        # Create response
        feedback_response = FeedbackResponse(
            feedback_id=feedback_result["feedback_id"],
            recommendation_id=feedback.recommendation_id,
            farmer_id=feedback.farmer_id,
            feedback_action=feedback.feedback_action,
            rating=feedback.rating,
            notes=feedback.notes,
            submitted_at=datetime.fromisoformat(feedback_result["stored_at"])
        )
        
        # Store additional implementation details if provided
        if feedback.implementation_details:
            background_tasks.add_task(
                db.store_implementation_details,
                feedback.recommendation_id,
                feedback.implementation_details
            )
        
        return feedback_response
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to submit feedback: {str(e)}"
        )

@router.get("/validate/{recommendation_id}")
async def validate_recommendation_safety(
    recommendation_id: str,
    db = Depends(get_database)
):
    """
    🛡️ Validate recommendation safety (for admin review)
    """
    
    try:
        # Get recommendation from database
        recommendations = await db.get_farmer_recommendations("", 1000)  # Get all recent
        
        target_rec = None
        for rec in recommendations:
            if rec.get("recommendation_id") == recommendation_id:
                target_rec = rec
                break
        
        if not target_rec:
            raise HTTPException(status_code=404, detail="Recommendation not found")
        
        # Validate safety
        safety_result = await intelligence_engine.validate_recommendation_safety(
            target_rec, 
            target_rec["domain"],
            {"farmer_id": target_rec["farmer_id"]}  # Simplified context
        )
        
        return {
            "recommendation_id": recommendation_id,
            "safety_validation": safety_result,
            "validated_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Safety validation failed: {str(e)}"
        )
