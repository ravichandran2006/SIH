# src/agents/supervisor_agent.py
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from src.core.agent_base import RecommendationContext, FarmerContext, AgentStatus
import logging

# Priority ordering for recommendations
PRIORITY_ORDER = {
    "URGENT": 1,
    "HIGH": 2,
    "MEDIUM": 3,
    "INFO": 4
}

class SupervisorAgent:
    """
    🎯 Central orchestration agent that evaluates triggers and coordinates domain agents
    """
    
    def __init__(self, tools_registry: Dict, domains_config: Dict):
        self.tools = tools_registry
        self.domains = domains_config
        self.trigger_rules = self._initialize_trigger_rules()
        self.active_recommendations = {}
        self.processing_queue = asyncio.Queue()
        self.agent_performance = {}
        
        print("🎯 SupervisorAgent initialized with comprehensive trigger system")
    
    def _initialize_trigger_rules(self) -> Dict[str, Dict[str, callable]]:
        """🔧 Load trigger evaluation rules for each domain"""
        return {
            "irrigation": {
                "soil_moisture_below_30%": lambda data: data.get("soil_moisture", 100) < 30,
                "soil_moisture_below_20%": lambda data: data.get("soil_moisture", 100) < 20,
                "weather_heatwave": lambda data: data.get("temperature", 0) > 40,
                "7_days_no_rain": lambda data: data.get("days_since_rain", 0) >= 7,
                "crop_wilting_detected": lambda data: data.get("crop_stress_index", 0) > 0.7,
                "evapotranspiration_high": lambda data: data.get("evapotranspiration", 0) > 6.0
            },
            "pest_control": {
                "unusual_leaf_damage": lambda data: data.get("leaf_damage_percent", 0) > 15,
                "high_humidity_pest_conditions": lambda data: (
                    data.get("humidity", 0) > 80 and data.get("temperature", 0) > 25
                ),
                "specific_pest_season": lambda data: data.get("pest_risk_level", "low") == "high",
                "pest_detected_nearby_farm": lambda data: data.get("nearby_pest_reports", 0) > 2,
                "temperature_humidity_threshold": lambda data: (
                    data.get("temperature", 0) > 30 and data.get("humidity", 0) > 70
                )
            },
            "crop_health": {
                "yellowing_leaves": lambda data: data.get("chlorophyll_index", 1.0) < 0.6,
                "stunted_growth": lambda data: data.get("growth_rate", 1.0) < 0.7,
                "flower_drop": lambda data: data.get("flowering_stress", False),
                "nutrient_deficiency_detected": lambda data: data.get("nutrient_deficiency", False),
                "disease_symptoms_identified": lambda data: data.get("disease_detected", False)
            },
            "market_advice": {
                "price_drop_alert": lambda data: data.get("price_change_percent", 0) < -10,
                "harvest_time_approaching": lambda data: data.get("days_to_harvest", 100) <= 15,
                "storage_recommendations": lambda data: data.get("post_harvest_needed", False),
                "demand_surge_detected": lambda data: data.get("market_demand_increase", 0) > 20,
                "seasonal_price_patterns": lambda data: data.get("seasonal_opportunity", False)
            },
            "government_schemes": {
                "new_scheme_announced": lambda data: data.get("new_schemes_available", False),
                "application_deadline_approaching": lambda data: data.get("deadline_within_days", 100) <= 30,
                "eligibility_criteria_matched": lambda data: data.get("scheme_eligible", False),
                "subsidy_available": lambda data: data.get("subsidy_opportunity", False)
            },
            "soil_management": {
                "soil_ph_imbalance": lambda data: data.get("soil_ph", 7.0) < 5.5 or data.get("soil_ph", 7.0) > 8.5,
                "nutrient_depletion": lambda data: data.get("soil_fertility_index", 1.0) < 0.6,
                "soil_compaction_detected": lambda data: data.get("soil_compaction", False),
                "organic_matter_low": lambda data: data.get("organic_matter_percent", 5.0) < 1.5
            },
            "fertilizer_management": {
                "nutrient_analysis_results": lambda data: data.get("soil_test_completed", False),
                "growth_stage_change": lambda data: data.get("crop_stage_changed", False),
                "fertilizer_schedule_due": lambda data: data.get("fertilizer_due", False)
            },
            "weather_advisory": {
                "extreme_weather_forecast": lambda data: data.get("extreme_weather_risk", "low") == "high",
                "frost_warning": lambda data: data.get("frost_risk", False),
                "heavy_rain_predicted": lambda data: data.get("heavy_rain_probability", 0) > 70,
                "drought_conditions": lambda data: data.get("drought_risk", "low") == "high"
            }
        }
    
    async def evaluate_triggers(self, farmer_context: FarmerContext, realtime_data: Dict) -> List[RecommendationContext]:
        """
        🔍 Evaluate all triggers against current data and farmer context
        Returns prioritized list of recommendations to generate
        """
        active_recommendations = []
        
        print(f"🔍 SupervisorAgent: Evaluating triggers for farmer {farmer_context.farmer_id}")
        
        # Log trigger evaluation start
        if "logging" in self.tools:
            await self.tools["logging"].execute(
                event_type="trigger_evaluation_started",
                event_data={
                    "farmer_id": farmer_context.farmer_id,
                    "data_points": len(realtime_data),
                    "domains_checked": len(self.domains)
                }
            )
        
        domain_trigger_results = {}
        
        for domain, config in self.domains.items():
            domain_triggers = []
            trigger_scores = {}
            
            # Check each trigger for this domain
            for trigger in config["triggers"]:
                if domain in self.trigger_rules and trigger in self.trigger_rules[domain]:
                    rule_function = self.trigger_rules[domain][trigger]
                    
                    try:
                        if rule_function(realtime_data):
                            domain_triggers.append(trigger)
                            trigger_scores[trigger] = self._calculate_trigger_intensity(trigger, realtime_data)
                            print(f"  ⚡ {domain}: {trigger} TRIGGERED (intensity: {trigger_scores[trigger]})")
                    except Exception as e:
                        print(f"  ❌ Error evaluating {domain}.{trigger}: {e}")
                        # Log error but continue processing
                        if "logging" in self.tools:
                            await self.tools["logging"].execute(
                                event_type="trigger_evaluation_error",
                                event_data={
                                    "domain": domain,
                                    "trigger": trigger,
                                    "error": str(e),
                                    "farmer_id": farmer_context.farmer_id
                                }
                            )
            
            domain_trigger_results[domain] = {"triggers": domain_triggers, "scores": trigger_scores}
            
            # If any triggers fired, create recommendation context
            if domain_triggers:
                recommendation = RecommendationContext(
                    domain=domain,
                    priority=config["priority"],
                    farmer_id=farmer_context.farmer_id,
                    field_id=farmer_context.farm_details.get("primary_field_id", f"{farmer_context.farmer_id}_field_1"),
                    triggered_by=domain_triggers,
                    relevant_data=self._extract_relevant_data(domain, realtime_data, farmer_context),
                    confidence_level=self._calculate_context_confidence(domain, domain_triggers, realtime_data, trigger_scores),
                    estimated_impact=self._estimate_recommendation_impact(domain, domain_triggers, trigger_scores),
                    processing_deadline=self._calculate_processing_deadline(config["priority"]),
                    context_metadata={
                        "trigger_scores": trigger_scores,
                        "data_freshness": realtime_data.get("data_timestamp", datetime.now().isoformat()),
                        "farmer_responsiveness": farmer_context.historical_data.get("response_rate", 0.7)
                    }
                )
                active_recommendations.append(recommendation)
        
        # Sort by priority and confidence
        active_recommendations.sort(
            key=lambda x: (PRIORITY_ORDER[x.priority], -x.confidence_level)
        )
        
        # Log results
        total_recommendations = len(active_recommendations)
        print(f"📋 SupervisorAgent: Generated {total_recommendations} recommendations")
        
        if "logging" in self.tools:
            await self.tools["logging"].execute(
                event_type="trigger_evaluation_completed",
                event_data={
                    "farmer_id": farmer_context.farmer_id,
                    "total_recommendations": total_recommendations,
                    "domain_results": domain_trigger_results,
                    "high_priority_count": len([r for r in active_recommendations if r.priority in ["URGENT", "HIGH"]])
                }
            )
        
        return active_recommendations
    
    def _calculate_trigger_intensity(self, trigger: str, data: Dict) -> float:
        """Calculate intensity/severity of triggered condition"""
        
        intensity_calculators = {
            "soil_moisture_below_30%": lambda d: max(0, (30 - d.get("soil_moisture", 30)) / 30),
            "soil_moisture_below_20%": lambda d: max(0, (20 - d.get("soil_moisture", 20)) / 20),
            "weather_heatwave": lambda d: max(0, (d.get("temperature", 40) - 40) / 10),
            "high_humidity_pest_conditions": lambda d: (d.get("humidity", 0) - 80) / 20,
            "price_drop_alert": lambda d: abs(d.get("price_change_percent", 0)) / 100,
            "pest_detected_nearby_farm": lambda d: min(1.0, d.get("nearby_pest_reports", 0) / 10)
        }
        
        calculator = intensity_calculators.get(trigger, lambda d: 0.5)  # Default intensity
        return min(1.0, max(0.0, calculator(data)))
    
    def _extract_relevant_data(self, domain: str, realtime_data: Dict, farmer_context: FarmerContext) -> Dict[str, Any]:
        """🎯 Extract domain-specific relevant data"""
        relevant_data = {
            "farmer_context": farmer_context,
            "timestamp": datetime.now().isoformat(),
            "data_quality_score": self._assess_data_quality(realtime_data)
        }
        
        # Domain-specific data extraction
        if domain == "irrigation":
            relevant_data.update({
                "soil_moisture": realtime_data.get("soil_moisture"),
                "weather": realtime_data.get("weather_forecast"),
                "crop_stage": realtime_data.get("crop_stage"),
                "field_size": farmer_context.farm_details.get("field_size_ha"),
                "irrigation_history": farmer_context.historical_data.get("irrigation_events", []),
                "water_source": farmer_context.farm_details.get("water_source", "borewell")
            })
        elif domain == "pest_control":
            relevant_data.update({
                "crop_type": farmer_context.farm_details.get("primary_crop"),
                "weather": realtime_data.get("weather_current"),
                "pest_history": farmer_context.historical_data.get("pest_issues", []),
                "nearby_farms": realtime_data.get("regional_pest_data", {}),
                "crop_stage": realtime_data.get("crop_stage"),
                "previous_treatments": farmer_context.historical_data.get("pest_treatments", [])
            })
        elif domain == "crop_health":
            relevant_data.update({
                "crop_type": farmer_context.farm_details.get("primary_crop"),
                "planting_date": farmer_context.farm_details.get("planting_date"),
                "satellite_data": realtime_data.get("satellite_indices"),
                "soil_conditions": realtime_data.get("soil_conditions"),
                "weather_stress": realtime_data.get("weather_stress_indicators"),
                "nutrition_history": farmer_context.historical_data.get("fertilizer_applications", [])
            })
        elif domain == "market_advice":
            relevant_data.update({
                "crop_type": farmer_context.farm_details.get("primary_crop"),
                "expected_harvest": farmer_context.farm_details.get("expected_harvest_date"),
                "market_location": farmer_context.location.get("nearest_market"),
                "storage_capacity": farmer_context.farm_details.get("storage_facilities"),
                "transportation": farmer_context.farm_details.get("transport_access"),
                "previous_sales": farmer_context.historical_data.get("market_transactions", [])
            })
        elif domain == "government_schemes":
            relevant_data.update({
                "farmer_category": farmer_context.farm_details.get("farmer_category", "small"),
                "land_size": farmer_context.farm_details.get("total_land_ha"),
                "crops": farmer_context.farm_details.get("crops_grown", []),
                "state": farmer_context.location.get("state"),
                "district": farmer_context.location.get("district"),
                "applied_schemes": farmer_context.historical_data.get("schemes_applied", [])
            })
        
        return relevant_data
    
    def _calculate_context_confidence(self, domain: str, triggers: List[str], 
                                    data: Dict, trigger_scores: Dict) -> float:
        """Calculate confidence level based on data quality and trigger strength"""
        
        base_confidence = 0.7
        
        # Increase confidence with more triggers
        trigger_bonus = min(0.2, len(triggers) * 0.05)
        
        # Weight by trigger intensity
        if trigger_scores:
            avg_intensity = sum(trigger_scores.values()) / len(trigger_scores)
            intensity_bonus = avg_intensity * 0.1
        else:
            intensity_bonus = 0
        
        # Adjust based on data quality and freshness
        data_quality_bonus = self._assess_data_quality(data) * 0.1
        
        # Domain-specific confidence adjustments
        domain_confidence = {
            "irrigation": 0.85,  # High confidence domain
            "pest_control": 0.75,  # Medium confidence
            "crop_health": 0.80,
            "market_advice": 0.70,
            "government_schemes": 0.90,  # High confidence for schemes
            "soil_management": 0.85,
            "fertilizer_management": 0.80,
            "weather_advisory": 0.85
        }
        
        domain_base = domain_confidence.get(domain, base_confidence)
        
        final_confidence = min(1.0, domain_base + trigger_bonus + intensity_bonus + data_quality_bonus)
        
        return round(final_confidence, 2)
    
    def _estimate_recommendation_impact(self, domain: str, triggers: List[str], trigger_scores: Dict) -> str:
        """Estimate potential impact of the recommendation"""
        
        critical_triggers = [
            "pest_detected_nearby_farm", "weather_heatwave", "disease_symptoms_identified",
            "extreme_weather_forecast", "soil_moisture_below_20%"
        ]
        
        high_impact_triggers = [
            "nutrient_deficiency_detected", "price_drop_alert", "harvest_time_approaching",
            "new_scheme_announced", "soil_ph_imbalance"
        ]
        
        # Check trigger severity
        if any(trigger in critical_triggers for trigger in triggers):
            return "HIGH"
        elif any(trigger in high_impact_triggers for trigger in triggers):
            return "MEDIUM"
        elif len(triggers) >= 3:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _calculate_processing_deadline(self, priority: str) -> datetime:
        """Calculate when recommendation must be processed by"""
        
        deadline_hours = {
            "URGENT": 1,    # 1 hour
            "HIGH": 4,      # 4 hours
            "MEDIUM": 12,   # 12 hours
            "INFO": 24      # 24 hours
        }
        
        hours = deadline_hours.get(priority, 24)
        return datetime.now() + timedelta(hours=hours)
    
    def _assess_data_quality(self, data: Dict) -> float:
        """Assess quality and freshness of input data"""
        
        quality_score = 0.5  # Base score
        
        # Check data freshness
        if "data_timestamp" in data:
            try:
                data_time = datetime.fromisoformat(data["data_timestamp"].replace('Z', '+00:00'))
                age_hours = (datetime.now() - data_time).total_seconds() / 3600
                
                if age_hours < 1:
                    quality_score += 0.3  # Very fresh
                elif age_hours < 6:
                    quality_score += 0.2  # Fresh
                elif age_hours < 24:
                    quality_score += 0.1  # Acceptable
                # else: no bonus for old data
            except:
                pass  # Invalid timestamp format
        
        # Check data completeness
        expected_fields = ["temperature", "humidity", "soil_moisture", "crop_stage"]
        present_fields = sum(1 for field in expected_fields if field in data and data[field] is not None)
        completeness_bonus = (present_fields / len(expected_fields)) * 0.2
        quality_score += completeness_bonus
        
        return min(1.0, quality_score)
    
    async def coordinate_agents(self, recommendations: List[RecommendationContext], 
                              agents_registry: Dict) -> List[Dict[str, Any]]:
        """
        🎯 Coordinate multiple domain agents to process recommendations
        """
        
        print(f"🎯 SupervisorAgent: Coordinating {len(recommendations)} recommendations")
        
        coordination_results = []
        
        # Group recommendations by priority for processing order
        priority_groups = {}
        for rec in recommendations:
            if rec.priority not in priority_groups:
                priority_groups[rec.priority] = []
            priority_groups[rec.priority].append(rec)
        
        # Process in priority order
        for priority in ["URGENT", "HIGH", "MEDIUM", "INFO"]:
            if priority in priority_groups:
                priority_recs = priority_groups[priority]
                print(f"  🔥 Processing {len(priority_recs)} {priority} recommendations")
                
                # Process urgent/high priority sequentially, others in parallel
                if priority in ["URGENT", "HIGH"]:
                    for rec in priority_recs:
                        result = await self._process_single_recommendation(rec, agents_registry)
                        coordination_results.append(result)
                else:
                    # Process medium/info priority in parallel
                    tasks = [
                        self._process_single_recommendation(rec, agents_registry) 
                        for rec in priority_recs
                    ]
                    parallel_results = await asyncio.gather(*tasks, return_exceptions=True)
                    
                    for result in parallel_results:
                        if isinstance(result, Exception):
                            print(f"❌ Agent processing error: {result}")
                            coordination_results.append({
                                "success": False,
                                "error": str(result),
                                "domain": "unknown"
                            })
                        else:
                            coordination_results.append(result)
        
        # Log coordination summary
        successful = len([r for r in coordination_results if r.get("success", False)])
        failed = len(coordination_results) - successful
        
        if "logging" in self.tools:
            await self.tools["logging"].execute(
                event_type="agent_coordination_completed",
                event_data={
                    "total_recommendations": len(recommendations),
                    "successful_processing": successful,
                    "failed_processing": failed,
                    "processing_summary": {
                        domain: len([r for r in coordination_results if r.get("domain") == domain])
                        for domain in set(r.get("domain", "unknown") for r in coordination_results)
                    }
                }
            )
        
        print(f"✅ SupervisorAgent: Coordination complete - {successful} successful, {failed} failed")
        
        return coordination_results
    
    async def _process_single_recommendation(self, context: RecommendationContext, 
                                           agents_registry: Dict) -> Dict[str, Any]:
        """Process a single recommendation with appropriate agent"""
        
        start_time = datetime.now()
        
        try:
            # Get the appropriate domain agent
            if context.domain not in agents_registry:
                raise Exception(f"No agent available for domain: {context.domain}")
            
            agent = agents_registry[context.domain]
            
            print(f"  🤖 {context.domain} Agent: Processing recommendation {context.triggered_by}")
            
            # Generate recommendation
            recommendation = await agent.generate_recommendation(context)
            
            processing_time = (datetime.now() - start_time).total_seconds() * 1000  # ms
            
            return {
                "success": True,
                "domain": context.domain,
                "recommendation": recommendation,
                "processing_time_ms": processing_time,
                "triggers": context.triggered_by,
                "confidence": recommendation.confidence,
                "priority": context.priority
            }
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            print(f"❌ {context.domain} Agent processing failed: {str(e)}")
            
            return {
                "success": False,
                "domain": context.domain,
                "error": str(e),
                "processing_time_ms": processing_time,
                "triggers": context.triggered_by,
                "fallback_advice": f"Manual consultation recommended for {context.domain}"
            }
