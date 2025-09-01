# src/tools/farmer_memory_tool.py
import os
from src.core.base_tool import BaseTool
import json
from typing import Dict, Any, List
from datetime import datetime, timedelta

class FarmerMemoryTool(BaseTool):
    def __init__(self):
        super().__init__("FarmerMemoryTool")
        self.required_params = ["farmer_id", "operation_type"]
        self.optional_params = ["time_period", "memory_type", "data_payload"]
        self.mongodb_url = os.getenv("MONGODB_CONNECTION_STRING")
        
    async def _fetch_real_data(self, farmer_id: str, operation_type: str, **kwargs) -> Dict[str, Any]:
        """
        Connect to farmer history database (MongoDB, PostgreSQL, etc.)
        """
        if not self.mongodb_url:
            raise Exception("MONGODB_CONNECTION_STRING not configured for farmer memory storage")
        
        memory_type = kwargs.get("memory_type", "both")  # short_term, long_term, both
        time_period = kwargs.get("time_period", "last_30_days")
        data_payload = kwargs.get("data_payload", {})
        
        try:
            # Primary: MongoDB farmer database
            from motor.motor_asyncio import AsyncIOMotorClient
            
            client = AsyncIOMotorClient(self.mongodb_url)
            db = client.farm_advisor
            
            if operation_type == "get_profile":
                return await self._get_farmer_profile(db, farmer_id)
            elif operation_type == "update_profile":
                return await self._update_farmer_profile(db, farmer_id, data_payload)
            elif operation_type == "get_history":
                return await self._get_farmer_history(db, farmer_id, time_period, memory_type)
            elif operation_type == "store_interaction":
                return await self._store_farmer_interaction(db, farmer_id, data_payload)
            elif operation_type == "get_preferences":
                return await self._get_farmer_preferences(db, farmer_id)
            elif operation_type == "update_preferences":
                return await self._update_farmer_preferences(db, farmer_id, data_payload)
            elif operation_type == "get_recommendations_history":
                return await self._get_recommendations_history(db, farmer_id, time_period)
            else:
                raise Exception(f"Unknown operation type: {operation_type}")
                
        except Exception as e:
            # Secondary: PostgreSQL database
            try:
                import asyncpg
                
                postgres_url = os.getenv("POSTGRES_CONNECTION_STRING")
                if postgres_url:
                    conn = await asyncpg.connect(postgres_url)
                    
                    if operation_type == "get_profile":
                        result = await self._get_profile_postgres(conn, farmer_id)
                    else:
                        result = {"data": "postgres_fallback", "operation": operation_type}
                    
                    await conn.close()
                    return result
                    
            except Exception as e2:
                # Tertiary: In-memory cache or file storage
                try:
                    import json
                    import os
                    
                    cache_dir = os.path.join(os.getcwd(), "data", "farmer_cache")
                    os.makedirs(cache_dir, exist_ok=True)
                    
                    cache_file = os.path.join(cache_dir, f"{farmer_id}.json")
                    
                    if operation_type in ["get_profile", "get_history", "get_preferences"]:
                        return await self._get_from_cache(cache_file, operation_type)
                    else:
                        return await self._store_to_cache(cache_file, operation_type, data_payload)
                        
                except Exception as e3:
                    raise Exception(f"All farmer memory storage methods failed. MongoDB: {str(e)}, PostgreSQL: {str(e2)}, Cache: {str(e3)}")
    
    async def _get_farmer_profile(self, db, farmer_id: str) -> Dict[str, Any]:
        """Get complete farmer profile from MongoDB"""
        
        profile = await db.farmer_profiles.find_one({"farmer_id": farmer_id})
        
        if profile:
            profile.pop("_id", None)  # Remove MongoDB ObjectId
            return {
                "farmer_profile": profile,
                "profile_completeness": self._calculate_profile_completeness(profile),
                "last_updated": profile.get("last_updated", datetime.now().isoformat()),
                "data_source": "mongodb_profile"
            }
        else:
            # Create default profile structure
            default_profile = {
                "farmer_id": farmer_id,
                "name": f"Farmer_{farmer_id}",
                "phone_number": farmer_id,  # Assuming farmer_id is phone
                "location": {
                    "state": "Unknown",
                    "district": "Unknown",
                    "coordinates": {"lat": 0, "lon": 0}
                },
                "farm_details": {
                    "total_land_ha": 1.0,
                    "primary_crop": "rice",
                    "farming_experience_years": 5,
                    "irrigation_method": "traditional",
                    "soil_type": "loamy"
                },
                "preferences": {
                    "notification_method": "sms",
                    "language": "english",
                    "notification_time": "08:00",
                    "advisory_frequency": "daily"
                },
                "registration_date": datetime.now().isoformat(),
                "profile_status": "incomplete"
            }
            
            # Store default profile
            await db.farmer_profiles.insert_one(default_profile)
            
            return {
                "farmer_profile": default_profile,
                "profile_completeness": 30,  # Basic info only
                "note": "Default profile created - needs completion"
            }
    
    async def _update_farmer_profile(self, db, farmer_id: str, updates: Dict) -> Dict[str, Any]:
        """Update farmer profile in MongoDB"""
        
        updates["last_updated"] = datetime.now().isoformat()
        
        result = await db.farmer_profiles.update_one(
            {"farmer_id": farmer_id},
            {"$set": updates},
            upsert=True
        )
        
        return {
            "updated": result.modified_count > 0 or result.upserted_id is not None,
            "farmer_id": farmer_id,
            "updates_applied": list(updates.keys()),
            "operation": "profile_update"
        }
    
    async def _get_farmer_history(self, db, farmer_id: str, time_period: str, memory_type: str) -> Dict[str, Any]:
        """Get farmer interaction and recommendation history"""
        
        # Parse time period
        if time_period == "last_7_days":
            start_date = datetime.now() - timedelta(days=7)
        elif time_period == "last_30_days":
            start_date = datetime.now() - timedelta(days=30)
        elif time_period == "last_3_months":
            start_date = datetime.now() - timedelta(days=90)
        elif time_period == "last_year":
            start_date = datetime.now() - timedelta(days=365)
        else:
            start_date = datetime.now() - timedelta(days=30)  # Default
        
        history_data = {}
        
        # Get recommendations history
        if memory_type in ["both", "recommendations"]:
            recommendations = await db.farmer_recommendations.find({
                "farmer_id": farmer_id,
                "timestamp": {"$gte": start_date}
            }).sort("timestamp", -1).to_list(length=100)
            
            history_data["recommendations"] = [
                {
                    "recommendation_id": rec.get("recommendation_id"),
                    "domain": rec.get("domain"),
                    "priority": rec.get("priority"),
                    "advice": rec.get("advice"),
                    "timestamp": rec.get("timestamp"),
                    "status": rec.get("status", "delivered"),
                    "farmer_response": rec.get("farmer_response")
                }
                for rec in recommendations
            ]
        
        # Get interactions history
        if memory_type in ["both", "interactions"]:
            interactions = await db.farmer_interactions.find({
                "farmer_id": farmer_id,
                "timestamp": {"$gte": start_date}
            }).sort("timestamp", -1).to_list(length=200)
            
            history_data["interactions"] = [
                {
                    "interaction_type": int_data.get("interaction_type"),
                    "details": int_data.get("details"),
                    "timestamp": int_data.get("timestamp"),
                    "outcome": int_data.get("outcome")
                }
                for int_data in interactions
            ]
        
        # Get feedback history
        if memory_type in ["both", "feedback"]:
            feedback = await db.farmer_feedback.find({
                "farmer_id": farmer_id,
                "timestamp": {"$gte": start_date}
            }).sort("timestamp", -1).to_list(length=50)
            
            history_data["feedback"] = feedback
        
        # Calculate statistics
        stats = self._calculate_farmer_stats(history_data)
        
        return {
            "farmer_id": farmer_id,
            "time_period": time_period,
            "history_data": history_data,
            "statistics": stats,
            "data_source": "mongodb_history"
        }
    
    async def _store_farmer_interaction(self, db, farmer_id: str, interaction_data: Dict) -> Dict[str, Any]:
        """Store farmer interaction in database"""
        
        interaction_record = {
            "farmer_id": farmer_id,
            "interaction_type": interaction_data.get("interaction_type", "general"),
            "details": interaction_data.get("details", {}),
            "timestamp": datetime.now().isoformat(),
            "session_id": interaction_data.get("session_id"),
            "outcome": interaction_data.get("outcome", "completed"),
            "metadata": interaction_data.get("metadata", {})
        }
        
        result = await db.farmer_interactions.insert_one(interaction_record)
        
        return {
            "stored": result.inserted_id is not None,
            "interaction_id": str(result.inserted_id) if result.inserted_id else None,
            "farmer_id": farmer_id,
            "interaction_type": interaction_record["interaction_type"]
        }
    
    async def _get_farmer_preferences(self, db, farmer_id: str) -> Dict[str, Any]:
        """Get farmer preferences and learned behaviors"""
        
        profile = await db.farmer_profiles.find_one(
            {"farmer_id": farmer_id},
            {"preferences": 1, "learned_preferences": 1}
        )
        
        if profile:
            base_preferences = profile.get("preferences", {})
            learned_preferences = profile.get("learned_preferences", {})
            
            # Merge preferences with learned behaviors
            combined_preferences = {**base_preferences, **learned_preferences}
            
            return {
                "farmer_id": farmer_id,
                "preferences": combined_preferences,
                "base_preferences": base_preferences,
                "learned_preferences": learned_preferences,
                "preference_confidence": self._calculate_preference_confidence(learned_preferences),
                "data_source": "mongodb_preferences"
            }
        else:
            return {
                "farmer_id": farmer_id,
                "preferences": {
                    "notification_method": "sms",
                    "language": "english",
                    "notification_time": "08:00",
                    "advisory_frequency": "daily"
                },
                "note": "Using default preferences"
            }
    
    async def _update_farmer_preferences(self, db, farmer_id: str, preference_updates: Dict) -> Dict[str, Any]:
        """Update farmer preferences based on behavior"""
        
        update_data = {
            "learned_preferences": preference_updates,
            "preference_last_updated": datetime.now().isoformat()
        }
        
        result = await db.farmer_profiles.update_one(
            {"farmer_id": farmer_id},
            {"$set": update_data},
            upsert=True
        )
        
        return {
            "updated": result.modified_count > 0 or result.upserted_id is not None,
            "farmer_id": farmer_id,
            "preferences_updated": list(preference_updates.keys()),
            "update_timestamp": update_data["preference_last_updated"]
        }
    
    async def _get_recommendations_history(self, db, farmer_id: str, time_period: str) -> Dict[str, Any]:
        """Get detailed recommendations history with analytics"""
        
        # Parse time period
        if time_period.startswith("last_"):
            days = int(time_period.split("_")[1])
            start_date = datetime.now() - timedelta(days=days)
        else:
            start_date = datetime.now() - timedelta(days=30)
        
        # Get recommendations with feedback
        pipeline = [
            {
                "$match": {
                    "farmer_id": farmer_id,
                    "timestamp": {"$gte": start_date}
                }
            },
            {
                "$lookup": {
                    "from": "farmer_feedback",
                    "localField": "recommendation_id",
                    "foreignField": "advice_id",
                    "as": "feedback"
                }
            },
            {
                "$sort": {"timestamp": -1}
            }
        ]
        
        recommendations = await db.farmer_recommendations.aggregate(pipeline).to_list(length=100)
        
        # Analyze recommendations
        analytics = self._analyze_recommendations(recommendations)
        
        return {
            "farmer_id": farmer_id,
            "time_period": time_period,
            "recommendations": recommendations,
            "analytics": analytics,
            "total_recommendations": len(recommendations),
            "data_source": "mongodb_recommendations_history"
        }
    
    def _calculate_profile_completeness(self, profile: Dict) -> int:
        """Calculate profile completeness percentage"""
        
        required_fields = [
            "name", "phone_number", "location.state", "location.district",
            "farm_details.total_land_ha", "farm_details.primary_crop",
            "preferences.notification_method", "preferences.language"
        ]
        
        completed = 0
        for field in required_fields:
            if "." in field:
                # Handle nested fields
                parts = field.split(".")
                value = profile
                for part in parts:
                    value = value.get(part, {}) if isinstance(value, dict) else {}
                if value and value != "Unknown":
                    completed += 1
            else:
                if profile.get(field) and profile.get(field) != "Unknown":
                    completed += 1
        
        return int((completed / len(required_fields)) * 100)
    
    def _calculate_farmer_stats(self, history_data: Dict) -> Dict[str, Any]:
        """Calculate farmer engagement and behavior statistics"""
        
        recommendations = history_data.get("recommendations", [])
        feedback = history_data.get("feedback", [])
        interactions = history_data.get("interactions", [])
        
        stats = {
            "total_recommendations": len(recommendations),
            "total_interactions": len(interactions),
            "total_feedback": len(feedback),
            "engagement_score": 0,
            "response_rate": 0,
            "preferred_domains": [],
            "activity_pattern": {}
        }
        
        if recommendations:
            # Calculate response rate
            responded = len([r for r in recommendations if r.get("farmer_response")])
            stats["response_rate"] = round((responded / len(recommendations)) * 100, 1)
            
            # Find preferred domains
            domain_counts = {}
            for rec in recommendations:
                domain = rec.get("domain", "unknown")
                domain_counts[domain] = domain_counts.get(domain, 0) + 1
            
            stats["preferred_domains"] = sorted(
                domain_counts.items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:3]
            
            # Calculate engagement score
            engagement_factors = [
                stats["response_rate"] / 100,  # Response rate factor
                min(len(interactions) / 10, 1.0),  # Interaction frequency factor
                min(len(feedback) / 5, 1.0)  # Feedback frequency factor
            ]
            
            stats["engagement_score"] = round(sum(engagement_factors) / len(engagement_factors) * 100, 1)
        
        return stats
    
    def _calculate_preference_confidence(self, learned_preferences: Dict) -> float:
        """Calculate confidence in learned preferences"""
        
        if not learned_preferences:
            return 0.0
        
        # Simple confidence based on number of learned preferences
        confidence = min(len(learned_preferences) / 10, 1.0)  # Max confidence at 10 learned preferences
        
        return round(confidence, 2)
    
    def _analyze_recommendations(self, recommendations: List) -> Dict[str, Any]:
        """Analyze recommendation patterns and effectiveness"""
        
        if not recommendations:
            return {"note": "No recommendations to analyze"}
        
        # Domain analysis
        domains = {}
        for rec in recommendations:
            domain = rec.get("domain", "unknown")
            domains[domain] = domains.get(domain, 0) + 1
        
        # Priority analysis
        priorities = {}
        for rec in recommendations:
            priority = rec.get("priority", "unknown")
            priorities[priority] = priorities.get(priority, 0) + 1
        
        # Response analysis
        responses = {}
        for rec in recommendations:
            feedback = rec.get("feedback", [])
            if feedback:
                response = feedback[0].get("action", "no_response")
            else:
                response = "no_response"
            responses[response] = responses.get(response, 0) + 1
        
        return {
            "domain_distribution": domains,
            "priority_distribution": priorities,
            "response_distribution": responses,
            "average_recommendations_per_week": round(len(recommendations) / 4, 1),  # Assuming 30 days = ~4 weeks
            "most_common_domain": max(domains, key=domains.get) if domains else "none",
            "response_rate": round((sum(responses.values()) - responses.get("no_response", 0)) / len(recommendations) * 100, 1)
        }
    
    async def _get_from_cache(self, cache_file: str, operation_type: str) -> Dict[str, Any]:
        """Get data from file cache"""
        
        try:
            with open(cache_file, 'r') as f:
                cache_data = json.load(f)
            
            return {
                "data": cache_data.get(operation_type, {}),
                "data_source": "file_cache",
                "note": "Using cached data - connect to database for real-time data"
            }
        except FileNotFoundError:
            return {
                "data": {},
                "data_source": "file_cache",
                "note": "No cached data available"
            }
    
    async def _store_to_cache(self, cache_file: str, operation_type: str, data: Dict) -> Dict[str, Any]:
        """Store data to file cache"""
        
        try:
            # Load existing cache
            try:
                with open(cache_file, 'r') as f:
                    cache_data = json.load(f)
            except FileNotFoundError:
                cache_data = {}
            
            # Update cache
            cache_data[operation_type] = data
            cache_data["last_updated"] = datetime.now().isoformat()
            
            # Save cache
            with open(cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2)
            
            return {
                "stored": True,
                "operation": operation_type,
                "data_source": "file_cache"
            }
        except Exception as e:
            return {
                "stored": False,
                "error": str(e),
                "data_source": "file_cache"
            }
    
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["farmer_id"] if "farmer_id" in data else ["data"]
        return any(field in data for field in required_fields)
