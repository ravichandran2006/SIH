# src/core/agent_base.py
import asyncio
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

class AgentStatus(Enum):
    IDLE = "idle"
    PROCESSING = "processing"
    COMPLETED = "completed"
    ERROR = "error"

@dataclass
class RecommendationContext:
    domain: str
    priority: str
    farmer_id: str
    field_id: str
    triggered_by: List[str]  # Which triggers fired
    relevant_data: Dict[str, Any]
    confidence_level: float
    estimated_impact: str  # HIGH, MEDIUM, LOW
    processing_deadline: datetime
    context_metadata: Dict[str, Any]

@dataclass
class FarmerContext:
    farmer_id: str
    name: str
    location: Dict[str, Any]  # coordinates, state, district
    farm_details: Dict[str, Any]  # size, crops, soil_type
    preferences: Dict[str, Any]  # notification_method, language
    historical_data: Dict[str, Any]
    current_season: str
    profile_completeness: float
    last_interaction: datetime

@dataclass
class AgentRecommendation:
    recommendation_id: str
    domain: str
    priority: str
    primary_action: str
    detailed_guidance: Dict[str, Any]
    confidence: float
    estimated_impact: str
    implementation_timeline: Dict[str, Any]
    cost_estimate: Dict[str, Any]
    success_metrics: List[str]
    follow_up_required: bool
    generated_at: datetime
    expires_at: Optional[datetime]

class BaseDomainAgent(ABC):
    """Base class for all domain-specific agents"""
    
    def __init__(self, domain_name: str, required_tools: List[str], tools_registry: Dict):
        self.domain_name = domain_name
        self.required_tools = required_tools
        self.tools = {name: tools_registry[name] for name in required_tools if name in tools_registry}
        self.missing_tools = [name for name in required_tools if name not in tools_registry]
        self.status = AgentStatus.IDLE
        self.processing_history = []
        self.performance_metrics = {"success_rate": 0.95, "avg_confidence": 0.85}
        
        if self.missing_tools:
            print(f"⚠️  {domain_name} Agent missing tools: {self.missing_tools}")
    
    @abstractmethod
    async def generate_recommendation(self, context: RecommendationContext) -> AgentRecommendation:
        """Generate domain-specific recommendation"""
        pass
    
    async def _log_agent_action(self, action: str, context: RecommendationContext, 
                               result: Dict, success: bool = True):
        """Log agent actions for monitoring"""
        if "logging" in self.tools:
            await self.tools["logging"].execute(
                event_type=f"{self.domain_name}_agent_action",
                event_data={
                    "action": action,
                    "farmer_id": context.farmer_id,
                    "triggers": context.triggered_by,
                    "result_summary": result.get("summary", "No summary"),
                    "success": success,
                    "confidence": result.get("confidence", 0.5),
                    "processing_time_ms": result.get("processing_time", 0)
                }
            )
    
    async def _validate_context(self, context: RecommendationContext) -> bool:
        """Validate that we have sufficient context for recommendations"""
        required_context = ["farmer_id", "field_id", "triggered_by"]
        return all(hasattr(context, field) and getattr(context, field) for field in required_context)
    
    def _calculate_confidence(self, tool_responses: List, base_confidence: float = 0.8) -> float:
        """Calculate overall confidence based on tool response quality"""
        if not tool_responses:
            return 0.3
        
        # Average confidence from tool responses
        tool_confidences = []
        for response in tool_responses:
            if hasattr(response, 'confidence'):
                tool_confidences.append(response.confidence)
        
        if tool_confidences:
            avg_tool_confidence = sum(tool_confidences) / len(tool_confidences)
            # Weighted average: 70% tool confidence, 30% base confidence
            return (0.7 * avg_tool_confidence) + (0.3 * base_confidence)
        
        return base_confidence
    
    def _determine_priority_level(self, triggers: List[str], context_data: Dict) -> str:
        """Determine priority level based on triggers and context"""
        urgent_triggers = ["pest_detected_nearby_farm", "weather_heatwave", "disease_symptoms_identified", 
                          "soil_moisture_below_20%", "extreme_weather_forecast"]
        high_triggers = ["pest_risk_high", "nutrient_deficiency_detected", "irrigation_required"]
        
        if any(trigger in urgent_triggers for trigger in triggers):
            return "URGENT"
        elif any(trigger in high_triggers for trigger in triggers):
            return "HIGH"
        elif len(triggers) >= 2:
            return "MEDIUM"
        else:
            return "INFO"
    
    def _format_for_farmer(self, technical_content: Dict, farmer_context: FarmerContext) -> Dict[str, Any]:
        """Format technical recommendations for farmer understanding"""
        language = farmer_context.preferences.get("language", "english")
        education_level = farmer_context.farm_details.get("education_level", "basic")
        
        # Simplify language based on farmer profile
        if education_level == "basic":
            return self._simplify_language(technical_content, language)
        else:
            return self._translate_content(technical_content, language)
    
    def _simplify_language(self, content: Dict, language: str) -> Dict[str, Any]:
        """Simplify technical language for basic education farmers"""
        # This would implement language simplification logic
        return {
            "simple_message": "Simplified farmer-friendly version",
            "key_actions": content.get("key_actions", []),
            "why_important": "Easy explanation of benefits",
            "how_to_do": "Step-by-step simple instructions"
        }
    
    def _translate_content(self, content: Dict, language: str) -> Dict[str, Any]:
        """Translate content to farmer's preferred language"""
        # This would implement translation logic
        return content  # Placeholder - would use translation API
