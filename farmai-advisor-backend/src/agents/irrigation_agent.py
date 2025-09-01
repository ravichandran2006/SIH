# src/agents/irrigation_agent.py
from src.core.agent_base import BaseDomainAgent, RecommendationContext, AgentRecommendation
from datetime import datetime, timedelta
from typing import Dict, Any
import math

class IrrigationAgent(BaseDomainAgent):
    """
    💧 Intelligent irrigation management agent
    Handles: soil moisture monitoring, weather-based irrigation, water optimization
    """
    
    def __init__(self, tools_registry: Dict):
        required_tools = [
            "soil_moisture", "weather_analysis", "irrigation_calculator", 
            "crop_stage_detection", "satellite_data"
        ]
        super().__init__("irrigation", required_tools, tools_registry)
        
        # Irrigation-specific configuration
        self.irrigation_thresholds = {
            "rice": {"critical": 20, "optimal": 40, "maximum": 90},
            "wheat": {"critical": 25, "optimal": 45, "maximum": 85},
            "cotton": {"critical": 30, "optimal": 50, "maximum": 80},
            "sugarcane": {"critical": 35, "optimal": 55, "maximum": 85}
        }
        
        print("💧 IrrigationAgent initialized with smart water management")
    
    async def generate_recommendation(self, context: RecommendationContext) -> AgentRecommendation:
        """🌊 Generate comprehensive irrigation recommendations"""
        
        self.status = "processing"
        start_time = datetime.now()
        
        try:
            print(f"💧 IrrigationAgent: Analyzing triggers {context.triggered_by}")
            
            # Step 1: Gather comprehensive water-related data
            water_data = await self._gather_water_intelligence(context)
            
            # Step 2: Analyze current irrigation needs
            irrigation_analysis = await self._analyze_irrigation_requirements(water_data, context)
            
            # Step 3: Generate water management strategy
            water_strategy = await self._develop_water_strategy(irrigation_analysis, context)
            
            # Step 4: Calculate costs and benefits
            economic_analysis = await self._calculate_irrigation_economics(water_strategy, context)
            
            # Step 5: Create actionable irrigation plan
            irrigation_plan = await self._create_irrigation_action_plan(
                water_strategy, economic_analysis, context
            )
            
            # Calculate overall confidence
            tool_responses = [water_data, irrigation_analysis, water_strategy]
            confidence = self._calculate_confidence(tool_responses, 0.85)
            
            recommendation = AgentRecommendation(
                recommendation_id=f"irrigation_{context.farmer_id}_{int(datetime.now().timestamp())}",
                domain="irrigation",
                priority=self._determine_priority_level(context.triggered_by, water_data),
                primary_action=irrigation_plan["primary_action"],
                detailed_guidance={
                    "water_analysis": water_data,
                    "irrigation_requirements": irrigation_analysis,
                    "water_strategy": water_strategy,
                    "action_plan": irrigation_plan,
                    "economic_analysis": economic_analysis,
                    "monitoring_schedule": self._create_monitoring_schedule(context),
                    "emergency_protocols": self._define_emergency_protocols(context)
                },
                confidence=confidence,
                estimated_impact="HIGH" if any("critical" in trigger for trigger in context.triggered_by) else "MEDIUM",
                implementation_timeline=irrigation_plan["timeline"],
                cost_estimate=economic_analysis["cost_breakdown"],
                success_metrics=[
                    "Soil moisture maintained above critical levels",
                    "Water use efficiency improved by 15%",
                    "Crop stress indicators reduced",
                    "Irrigation costs optimized"
                ],
                follow_up_required=True,
                generated_at=datetime.now(),
                expires_at=datetime.now() + timedelta(hours=12)
            )
            
            # Log successful processing
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            await self._log_agent_action(
                "irrigation_recommendation_generated", 
                context, 
                {
                    "summary": irrigation_plan["primary_action"],
                    "confidence": confidence,
                    "processing_time": processing_time,
                    "water_savings_potential": economic_analysis.get("water_savings_liters", 0)
                }
            )
            
            self.status = "completed"
            return recommendation
        
        except Exception as e:
            self.status = "error"
            await self._log_agent_action(
                "irrigation_processing_failed", 
                context, 
                {"error": str(e), "triggers": context.triggered_by}, 
                success=False
            )
            raise Exception(f"IrrigationAgent failed: {str(e)}")
    
    async def _gather_water_intelligence(self, context: RecommendationContext) -> Dict[str, Any]:
        """💧 Gather comprehensive water and soil data"""
        
        water_intel = {
            "soil_conditions": {},
            "weather_impact": {},
            "crop_water_needs": {},
            "water_availability": {},
            "satellite_insights": {}
        }
        
        # Get soil moisture data
        if "soil_moisture" in self.tools:
            soil_result = await self.tools["soil_moisture"].execute(
                field_id=context.field_id,
                depth_cm=30,  # Root zone depth
                location_coords=context.relevant_data["farmer_context"].location.get("coordinates", {})
            )
            water_intel["soil_conditions"] = soil_result.data
        
        # Get weather analysis
        if "weather_analysis" in self.tools:
            farmer_location = context.relevant_data["farmer_context"].location.get("coordinates", {})
            if farmer_location:
                weather_result = await self.tools["weather_analysis"].execute(
                    latitude=farmer_location.get("lat", 12.9716),
                    longitude=farmer_location.get("lon", 77.5946),
                    days_forecast=7,
                    include_agro_data=True
                )
                water_intel["weather_impact"] = weather_result.data
        
        # Get crop stage and water requirements
        if "crop_stage_detection" in self.tools:
            crop_result = await self.tools["crop_stage_detection"].execute(
                crop_type=context.relevant_data["farmer_context"].farm_details.get("primary_crop", "rice"),
                planting_date=context.relevant_data["farmer_context"].farm_details.get("planting_date", "2024-06-01"),
                field_images=[]  # Would be populated with actual field images
            )
            water_intel["crop_water_needs"] = crop_result.data
        
        # Get satellite vegetation data
        if "satellite_data" in self.tools:
            field_coords = context.relevant_data["farmer_context"].farm_details.get("coordinates", {})
            if field_coords:
                satellite_result = await self.tools["satellite_data"].execute(
                    field_coordinates=field_coords,
                    data_type="soil_moisture",
                    date_range="last_7_days"
                )
                water_intel["satellite_insights"] = satellite_result.data
        
        return water_intel
    
    async def _analyze_irrigation_requirements(self, water_data: Dict, context: RecommendationContext) -> Dict[str, Any]:
        """🔍 Analyze detailed irrigation requirements"""
        
        crop_type = context.relevant_data["farmer_context"].farm_details.get("primary_crop", "rice")
        field_size = context.relevant_data.get("field_size", 1.0)
        
        # Use irrigation calculator tool
        if "irrigation_calculator" in self.tools:
            calc_result = await self.tools["irrigation_calculator"].execute(
                crop_type=crop_type,
                soil_moisture=water_data["soil_conditions"].get("moisture_percentage", 45),
                weather_forecast=water_data["weather_impact"],
                field_size_ha=field_size,
                soil_type=context.relevant_data["farmer_context"].farm_details.get("soil_type", "loamy"),
                irrigation_method=context.relevant_data["farmer_context"].farm_details.get("irrigation_method", "drip"),
                crop_stage=water_data["crop_water_needs"].get("current_stage", "vegetative")
            )
            
            return calc_result.data
        else:
            # Fallback calculation
            return self._fallback_irrigation_calculation(water_data, crop_type, field_size)
    
    def _fallback_irrigation_calculation(self, water_data: Dict, crop_type: str, field_size: float) -> Dict[str, Any]:
        """Fallback irrigation calculation when tool is unavailable"""
        
        current_moisture = water_data["soil_conditions"].get("moisture_percentage", 45)
        thresholds = self.irrigation_thresholds.get(crop_type, self.irrigation_thresholds["rice"])
        
        irrigation_needed = max(0, thresholds["optimal"] - current_moisture)
        water_amount_mm = irrigation_needed * 0.5  # Simplified calculation
        
        return {
            "irrigation_amount_mm": water_amount_mm,
            "irrigation_amount_liters": water_amount_mm * field_size * 10000,
            "irrigation_duration_hours": water_amount_mm / 5,  # Simplified
            "urgency": "high" if current_moisture < thresholds["critical"] else "medium",
            "fallback_calculation": True
        }
    
    async def _develop_water_strategy(self, irrigation_analysis: Dict, context: RecommendationContext) -> Dict[str, Any]:
        """🎯 Develop comprehensive water management strategy"""
        
        strategy = {
            "immediate_actions": [],
            "short_term_plan": [],
            "long_term_optimization": [],
            "water_conservation": [],
            "efficiency_improvements": []
        }
        
        # Determine immediate actions based on urgency
        irrigation_amount = irrigation_analysis.get("irrigation_amount_mm", 0)
        
        if irrigation_amount > 0:
            strategy["immediate_actions"].extend([
                f"Apply {irrigation_amount}mm of water immediately",
                "Check irrigation system for optimal distribution",
                "Monitor soil moisture after 24 hours"
            ])
        
        # Short-term planning (next 7 days)
        weather_forecast = context.relevant_data.get("weather", {}).get("forecast", [])
        if weather_forecast:
            rain_expected = any(day.get("precipitation_mm", 0) > 10 for day in weather_forecast[:3])
            if rain_expected:
                strategy["short_term_plan"].append("Delay next irrigation due to expected rainfall")
            else:
                strategy["short_term_plan"].append("Schedule next irrigation in 3-5 days")
        
        # Water conservation measures
        strategy["water_conservation"].extend([
            "Use mulching to reduce evaporation",
            "Irrigate during early morning (5-8 AM)",
            "Check for water leaks in distribution system",
            "Consider rainwater harvesting for future use"
        ])
        
        # Efficiency improvements
        current_method = context.relevant_data["farmer_context"].farm_details.get("irrigation_method", "flood")
        if current_method in ["flood", "furrow"]:
            strategy["efficiency_improvements"].extend([
                "Consider upgrading to drip irrigation for 40-60% water savings",
                "Install moisture sensors for precision irrigation",
                "Use timer-based irrigation systems"
            ])
        
        return strategy
    
    async def _calculate_irrigation_economics(self, water_strategy: Dict, context: RecommendationContext) -> Dict[str, Any]:
        """💰 Calculate economic impact of irrigation recommendations"""
        
        field_size = context.relevant_data.get("field_size", 1.0)
        
        # Estimate costs
        water_cost_per_1000L = 15  # INR - location specific
        electricity_cost_per_hour = 25  # INR
        
        # Mock calculation - would integrate with actual cost data
        irrigation_cost = field_size * 500  # Base cost per hectare
        potential_yield_increase = field_size * 0.5  # Tons
        additional_revenue = potential_yield_increase * 2000  # INR per ton
        
        return {
            "cost_breakdown": {
                "water_cost": round(irrigation_cost * 0.6, 2),
                "electricity_cost": round(irrigation_cost * 0.3, 2),
                "labor_cost": round(irrigation_cost * 0.1, 2),
                "total_cost": irrigation_cost
            },
            "benefits": {
                "yield_increase_tons": potential_yield_increase,
                "additional_revenue": additional_revenue,
                "water_savings_liters": field_size * 5000,  # If efficiency improved
                "net_benefit": additional_revenue - irrigation_cost
            },
            "roi_percentage": round(((additional_revenue - irrigation_cost) / irrigation_cost) * 100, 1) if irrigation_cost > 0 else 0
        }
    
    async def _create_irrigation_action_plan(self, water_strategy: Dict, economic_analysis: Dict, 
                                           context: RecommendationContext) -> Dict[str, Any]:
        """📋 Create detailed, actionable irrigation plan"""
        
        # Determine primary action based on triggers and analysis
        urgent_triggers = ["soil_moisture_below_20%", "crop_wilting_detected", "weather_heatwave"]
        is_urgent = any(trigger in urgent_triggers for trigger in context.triggered_by)
        
        if is_urgent:
            primary_action = "IMMEDIATE IRRIGATION REQUIRED - Apply water within 2 hours"
        elif water_strategy["immediate_actions"]:
            primary_action = water_strategy["immediate_actions"][0]
        else:
            primary_action = "Monitor soil moisture and prepare for next irrigation cycle"
        
        action_plan = {
            "primary_action": primary_action,
            "detailed_steps": [
                {
                    "step": 1,
                    "action": "Check irrigation system functionality",
                    "time_required": "15 minutes",
                    "priority": "HIGH"
                },
                {
                    "step": 2,
                    "action": "Apply calculated water amount",
                    "time_required": "2-4 hours",
                    "priority": "HIGH" if is_urgent else "MEDIUM"
                },
                {
                    "step": 3,
                    "action": "Monitor soil response",
                    "time_required": "Daily for 3 days",
                    "priority": "MEDIUM"
                }
            ],
            "timeline": {
                "immediate": "0-2 hours: System check and irrigation start",
                "short_term": "24-48 hours: Monitor soil moisture recovery",
                "follow_up": "3-7 days: Assess crop response and plan next cycle"
            },
            "resources_needed": [
                "Water supply access",
                "Functional irrigation system",
                "Soil moisture monitoring method"
            ],
            "success_indicators": [
                "Soil moisture increases to optimal range",
                "No visible crop stress signs",
                "Uniform water distribution achieved"
            ]
        }
        
        return action_plan
    
    def _create_monitoring_schedule(self, context: RecommendationContext) -> Dict[str, Any]:
        """📊 Create irrigation monitoring schedule"""
        
        return {
            "daily_checks": [
                "Visual crop inspection for stress signs",
                "Soil moisture at root zone depth",
                "Weather forecast review"
            ],
            "weekly_assessments": [
                "Irrigation system performance",
                "Water use efficiency calculation",
                "Crop growth response evaluation"
            ],
            "monthly_reviews": [
                "Overall water management effectiveness",
                "Cost analysis and optimization opportunities",
                "System maintenance and upgrades"
            ],
            "alert_conditions": [
                "Soil moisture drops below critical threshold",
                "Extreme weather events predicted",
                "Irrigation system malfunction detected"
            ]
        }
    
    def _define_emergency_protocols(self, context: RecommendationContext) -> Dict[str, Any]:
        """🚨 Define emergency irrigation protocols"""
        
        return {
            "drought_emergency": {
                "trigger": "No rainfall for 15+ days and soil moisture <20%",
                "actions": [
                    "Implement water rationing strategy",
                    "Prioritize critical growth stages",
                    "Explore alternative water sources"
                ]
            },
            "system_failure": {
                "trigger": "Irrigation system breakdown",
                "actions": [
                    "Arrange temporary water supply",
                    "Manual irrigation for critical areas",
                    "Emergency repair contacts"
                ]
            },
            "extreme_weather": {
                "trigger": "Heatwave or severe weather warning",
                "actions": [
                    "Increase irrigation frequency",
                    "Provide shade/protection if possible",
                    "Monitor crops hourly during extreme conditions"
                ]
            }
        }
