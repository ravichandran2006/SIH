# src/tools/feedback_storage_tool.py
import os
from src.core.base_tool import BaseTool
import random
from typing import List, Dict, Any Dict, Any
from datetime import datetime

class FeedbackStorageTool(BaseTool):
    def __init__(self):
        super().__init__("FeedbackStorageTool")
        self.required_params = ["advice_id", "farmer_id", "feedback_action"]
        self.optional_params = ["notes", "rating", "effectiveness_score"]
        self.use_mock_data = os.getenv("USE_MOCK_DATA", "true").lower() == "true"
        self.mongodb_url = os.getenv("MONGODB_CONNECTION_STRING")
        
    async def _fetch_real_data(self, advice_id: str, farmer_id: str, 
                             feedback_action: str, **kwargs) -> Dict[str, Any]:
        """
        Store farmer feedback with dual mode: Real DB + Mock data
        """
        
        # 🎯 MOCK DATA MODE (Development/Testing)
        if self.use_mock_data:
            return await self._handle_mock_feedback(advice_id, farmer_id, feedback_action, **kwargs)
        
        # 💰 REAL DATABASE MODE (Production)
        if not self.mongodb_url:
            raise Exception("MONGODB_CONNECTION_STRING required for real feedback storage")
        
        try:
            # Primary: MongoDB Production Database
            from motor.motor_asyncio import AsyncIOMotorClient
            
            client = AsyncIOMotorClient(self.mongodb_url)
            db = client.farm_advisor
            
            feedback_data = {
                "feedback_id": f"fb_{int(datetime.now().timestamp())}_{farmer_id}",
                "advice_id": advice_id,
                "farmer_id": farmer_id,
                "feedback_action": feedback_action,  # accepted, modified, rejected, ignored
                "rating": kwargs.get("rating"),  # 1-5 scale
                "effectiveness_score": kwargs.get("effectiveness_score"),  # 1-10 scale
                "notes": kwargs.get("notes", ""),
                "submitted_at": datetime.now().isoformat(),
                "processed": False,
                "analysis_required": feedback_action in ["rejected", "modified"],
                "metadata": {
                    "user_agent": kwargs.get("user_agent"),
                    "app_version": kwargs.get("app_version"),
                    "response_time_seconds": kwargs.get("response_time"),
                    "interaction_method": kwargs.get("method", "app")  # app, sms, whatsapp
                }
            }
            
            # Store feedback
            result = await db.farmer_feedback.insert_one(feedback_data)
            
            # Update recommendation status
            await db.farmer_recommendations.update_one(
                {"recommendation_id": advice_id},
                {"$set": {
                    "farmer_response": feedback_action,
                    "feedback_received_at": datetime.now().isoformat(),
                    "status": "responded"
                }}
            )
            
            # Trigger analysis for negative feedback
            if feedback_action in ["rejected", "modified"] or (kwargs.get("rating", 5) <= 2):
                await self._trigger_feedback_analysis(db, feedback_data)
            
            # Update farmer satisfaction score
            await self._update_farmer_satisfaction(db, farmer_id, feedback_action, kwargs.get("rating"))
            
            await client.close()
            
            return {
                "success": True,
                "feedback_id": feedback_data["feedback_id"],
                "stored_at": feedback_data["submitted_at"],
                "analysis_triggered": feedback_data["analysis_required"],
                "farmer_satisfaction_updated": True,
                "data_source": "mongodb_production"
            }
            
        except Exception as e:
            # Secondary: PostgreSQL fallback
            try:
                postgres_url = os.getenv("POSTGRES_CONNECTION_STRING")
                if postgres_url:
                    import asyncpg
                    
                    conn = await asyncpg.connect(postgres_url)
                    
                    query = """
                    INSERT INTO farmer_feedback 
                    (advice_id, farmer_id, feedback_action, rating, notes, submitted_at)
                    VALUES ($1, $2, $3, $4, $5, $6)
                    RETURNING feedback_id
                    """
                    
                    feedback_id = await conn.fetchval(
                        query, advice_id, farmer_id, feedback_action, 
                        kwargs.get("rating"), kwargs.get("notes", ""), datetime.now()
                    )
                    
                    await conn.close()
                    
                    return {
                        "success": True,
                        "feedback_id": str(feedback_id),
                        "data_source": "postgresql_fallback"
                    }
                    
            except Exception as e2:
                raise Exception(f"All feedback storage methods failed. MongoDB: {str(e)}, PostgreSQL: {str(e2)}")
    
    async def _handle_mock_feedback(self, advice_id: str, farmer_id: str, 
                                   feedback_action: str, **kwargs) -> Dict[str, Any]:
        """🎯 COMPREHENSIVE MOCK FEEDBACK SYSTEM"""
        
        import json
        import random
        
        # Create mock feedback storage directory
        mock_dir = os.path.join(os.getcwd(), "data", "mock_feedback")
        os.makedirs(mock_dir, exist_ok=True)
        
        feedback_data = {
            "feedback_id": f"mock_fb_{int(datetime.now().timestamp())}_{farmer_id}",
            "advice_id": advice_id,
            "farmer_id": farmer_id,
            "feedback_action": feedback_action,
            "rating": kwargs.get("rating", random.randint(3, 5)),  # Mock positive bias
            "effectiveness_score": kwargs.get("effectiveness_score", random.randint(6, 9)),
            "notes": kwargs.get("notes", self._generate_mock_notes(feedback_action)),
            "submitted_at": datetime.now().isoformat(),
            "processed": False,
            "analysis_required": feedback_action in ["rejected", "modified"],
            "mock_analytics": {
                "farmer_satisfaction_trend": "improving" if feedback_action == "accepted" else "needs_attention",
                "recommendation_effectiveness": random.uniform(0.7, 0.95),
                "similar_feedback_count": random.randint(2, 15),
                "improvement_suggestions": self._generate_improvement_suggestions(feedback_action)
            }
        }
        
        # Store in mock file
        mock_file = os.path.join(mock_dir, f"feedback_{farmer_id}.json")
        
        try:
            with open(mock_file, 'r') as f:
                farmer_feedback = json.load(f)
        except FileNotFoundError:
            farmer_feedback = {"feedback_history": [], "analytics": {}}
        
        farmer_feedback["feedback_history"].append(feedback_data)
        farmer_feedback["analytics"] = self._calculate_mock_analytics(farmer_feedback["feedback_history"])
        
        with open(mock_file, 'w') as f:
            json.dump(farmer_feedback, f, indent=2)
        
        return {
            "success": True,
            "feedback_id": feedback_data["feedback_id"],
            "stored_at": feedback_data["submitted_at"],
            "analysis_triggered": feedback_data["analysis_required"],
            "farmer_satisfaction_updated": True,
            "mock_insights": feedback_data["mock_analytics"],
            "total_feedback_count": len(farmer_feedback["feedback_history"]),
            "data_source": "mock_storage",
            "note": "📊 MOCK DATA - Switch to real DB by setting USE_MOCK_DATA=false"
        }
    
    def _generate_mock_notes(self, action: str) -> str:
        """Generate realistic mock feedback notes"""
        
        mock_notes = {
            "accepted": [
                "Very helpful advice, implemented immediately",
                "Good timing, exactly what I needed",
                "Clear instructions, easy to follow",
                "Worked well, saw improvement in 3 days",
                "Appreciate the detailed guidance"
            ],
            "modified": [
                "Good advice but adjusted timing to morning",
                "Used organic alternative instead of chemical",
                "Applied to half field first as trial",
                "Combined with traditional method",
                "Reduced dosage based on local experience"
            ],
            "rejected": [
                "Too expensive for my budget",
                "Weather conditions not suitable",
                "No local availability of recommended inputs",
                "Conflicts with traditional practice",
                "Previous experience with method was poor"
            ],
            "ignored": [
                "Missed the notification",
                "Too busy with other farm work",
                "Waiting for better weather",
                "Need to consult with family first",
                ""  # No notes
            ]
        }
        
        return random.choice(mock_notes.get(action, ["No specific notes"]))
    
    def _generate_improvement_suggestions(self, action: str) -> List[str]:
        """Generate mock improvement suggestions"""
        
        suggestions = {
            "accepted": [
                "Continue providing timely recommendations",
                "Consider adding more visual guides",
                "Include cost-benefit analysis"
            ],
            "modified": [
                "Provide alternative options upfront",
                "Include local adaptation guidelines",
                "Consider farmer's traditional methods"
            ],
            "rejected": [
                "Focus on cost-effective solutions",
                "Check local input availability",
                "Provide gradual transition approaches",
                "Include risk mitigation strategies"
            ],
            "ignored": [
                "Improve notification timing",
                "Use multiple communication channels",
                "Simplify recommendation format",
                "Add urgency indicators"
            ]
        }
        
        return suggestions.get(action, ["Monitor farmer preferences"])
    
    def _calculate_mock_analytics(self, feedback_history: List) -> Dict[str, Any]:
        """Calculate mock analytics from feedback history"""
        
        if not feedback_history:
            return {}
        
        total = len(feedback_history)
        accepted = len([f for f in feedback_history if f["feedback_action"] == "accepted"])
        rejected = len([f for f in feedback_history if f["feedback_action"] == "rejected"])
        
        return {
            "total_feedback": total,
            "acceptance_rate": round((accepted / total) * 100, 1),
            "rejection_rate": round((rejected / total) * 100, 1),
            "average_rating": round(sum(f.get("rating", 4) for f in feedback_history) / total, 1),
            "engagement_score": min(95, 60 + (total * 2)),  # Increases with more feedback
            "last_7_days_trend": "stable",  # Mock trend
            "improvement_areas": ["timing", "cost_consideration", "local_adaptation"]
        }
    
    async def _trigger_feedback_analysis(self, db, feedback_data: Dict):
        """Trigger analysis for negative feedback (Production mode)"""
        
        analysis_task = {
            "task_type": "feedback_analysis",
            "feedback_id": feedback_data["feedback_id"],
            "priority": "high" if feedback_data["feedback_action"] == "rejected" else "medium",
            "analysis_points": [
                "Why was the recommendation rejected/modified?",
                "What alternative approach could work?",
                "Are there patterns with this farmer?",
                "How to improve future recommendations?"
            ],
            "created_at": datetime.now().isoformat(),
            "status": "pending"
        }
        
        await db.analysis_tasks.insert_one(analysis_task)
    
    async def _update_farmer_satisfaction(self, db, farmer_id: str, action: str, rating: int):
        """Update farmer satisfaction metrics (Production mode)"""
        
        satisfaction_change = {
            "accepted": +5,
            "modified": +2,
            "rejected": -10,
            "ignored": -2
        }
        
        change = satisfaction_change.get(action, 0)
        if rating:
            change += (rating - 3) * 2  # Adjust based on rating
        
        await db.farmer_profiles.update_one(
            {"farmer_id": farmer_id},
            {
                "$inc": {"satisfaction_score": change},
                "$set": {"satisfaction_last_updated": datetime.now().isoformat()}
            }
        )
    
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["success", "feedback_id"]
        return all(field in data for field in required_fields) and \
               isinstance(data["success"], bool)
