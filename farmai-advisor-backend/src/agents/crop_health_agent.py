# src/agents/crop_health_agent.py
from src.core.agent_base import BaseDomainAgent, RecommendationContext, AgentRecommendation
from datetime import datetime, timedelta
from typing import Dict, Any, List

class CropHealthAgent(BaseDomainAgent):
    """
    🌾 Intelligent crop health and nutrition management agent
    Handles: growth monitoring, nutrition management, disease prevention, yield optimization
    """
    
    def __init__(self, tools_registry: Dict):
        required_tools = [
            "crop_stage_detection", "nutrient_analysis", "disease_detection",
            "satellite_data", "weather_analysis", "soil_moisture"
        ]
        super().__init__("crop_health", required_tools, tools_registry)
        
        # Crop health indicators and thresholds
        self.health_thresholds = {
            "ndvi": {"excellent": 0.8, "good": 0.6, "poor": 0.4},
            "chlorophyll": {"optimal": 45, "adequate": 35, "deficient": 25},
            "growth_rate": {"normal": 1.0, "slow": 0.7, "stunted": 0.5}
        }
        
        # Nutrition deficiency symptoms
        self.deficiency_symptoms = {
            "nitrogen": ["yellowing_lower_leaves", "stunted_growth", "delayed_maturity"],
            "phosphorus": ["purple_leaf_tinge", "poor_root_development", "delayed_flowering"],
            "potassium": ["brown_leaf_edges", "weak_stems", "poor_fruit_quality"],
            "iron": ["yellowing_young_leaves", "green_veins", "interveinal_chlorosis"]
        }
        
        print("🌾 CropHealthAgent initialized with nutrition expertise")
    
    async def generate_recommendation(self, context: RecommendationContext) -> AgentRecommendation:
        """🔍 Generate comprehensive crop health recommendations"""
        
        self.status = "processing"
        start_time = datetime.now()
        
        try:
            print(f"🌾 CropHealthAgent: Analyzing crop health {context.triggered_by}")
            
            # Step 1: Comprehensive health assessment
            health_assessment = await self._assess_crop_health(context)
            
            # Step 2: Nutritional analysis and deficiency detection
            nutrition_analysis = await self._analyze_nutrition_status(health_assessment, context)
            
            # Step 3: Disease risk and detection
            disease_assessment = await self._assess_disease_risks(context)
            
            # Step 4: Growth optimization strategy
            growth_strategy = await self._develop_growth_optimization_strategy(
                health_assessment, nutrition_analysis, disease_assessment, context
            )
            
            # Step 5: Create intervention plan
            intervention_plan = await self._create_health_intervention_plan(growth_strategy, context)
            
            # Calculate confidence based on data completeness and accuracy
            tool_responses = [health_assessment, nutrition_analysis, disease_assessment]
            confidence = self._calculate_confidence(tool_responses, 0.82)
            
            recommendation = AgentRecommendation(
                recommendation_id=f"crop_health_{context.farmer_id}_{int(datetime.now().timestamp())}",
                domain="crop_health",
                priority=self._determine_priority_level(context.triggered_by, health_assessment),
                primary_action=intervention_plan["primary_intervention"],
                detailed_guidance={
                    "health_assessment": health_assessment,
                    "nutrition_analysis": nutrition_analysis,
                    "disease_assessment": disease_assessment,
                    "growth_strategy": growth_strategy,
                    "intervention_plan": intervention_plan,
                    "monitoring_protocol": self._create_health_monitoring_protocol(context),
                    "nutrition_schedule": self._create_nutrition_schedule(nutrition_analysis, context),
                    "preventive_measures": self._define_preventive_health_measures(context)
                },
                confidence=confidence,
                estimated_impact="HIGH" if any("critical" in trigger for trigger in context.triggered_by) else "MEDIUM",
                implementation_timeline=intervention_plan["implementation_timeline"],
                cost_estimate=intervention_plan["cost_estimate"],
                success_metrics=[
                    "Crop health score improved by 15%",
                    "Nutrient deficiencies corrected",
                    "Disease incidence minimized",
                    "Growth rate normalized",
                    "Yield potential optimized"
                ],
                follow_up_required=True,
                generated_at=datetime.now(),
                expires_at=datetime.now() + timedelta(days=7)  # Health recommendations valid for a week
            )
            
            # Log processing success
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            await self._log_agent_action(
                "crop_health_recommendation_generated",
                context,
                {
                    "summary": intervention_plan["primary_intervention"],
                    "confidence": confidence,
                    "processing_time": processing_time,
                    "health_score": health_assessment.get("overall_health_score", 0),
                    "deficiencies_detected": len(nutrition_analysis.get("deficiencies", []))
                }
            )
            
            self.status = "completed"
            return recommendation
            
        except Exception as e:
            self.status = "error"
            await self._log_agent_action(
                "crop_health_processing_failed",
                context,
                {"error": str(e), "triggers": context.triggered_by},
                success=False
            )
            raise Exception(f"CropHealthAgent failed: {str(e)}")
    
    async def _assess_crop_health(self, context: RecommendationContext) -> Dict[str, Any]:
        """🔍 Comprehensive crop health assessment"""
        
        assessment = {
            "overall_health_score": 75,  # Default
            "growth_status": {},
            "vegetation_indices": {},
            "environmental_stress": {},
            "physical_observations": {}
        }
        
        # Get satellite-based vegetation indices
        if "satellite_data" in self.tools:
            field_coords = context.relevant_data["farmer_context"].farm_details.get("coordinates", {})
            if field_coords:
                satellite_result = await self.tools["satellite_data"].execute(
                    field_coordinates=field_coords,
                    data_type="crop_health",
                    date_range="last_14_days"
                )
                assessment["vegetation_indices"] = satellite_result.data.get("vegetation_indices", {})
        
        # Get crop stage and growth analysis
        if "crop_stage_detection" in self.tools:
            stage_result = await self.tools["crop_stage_detection"].execute(
                crop_type=context.relevant_data.get("crop_type", "rice"),
                planting_date=context.relevant_data["farmer_context"].farm_details.get("planting_date", "2024-06-01"),
                field_images=[]
            )
            assessment["growth_status"] = stage_result.data
        
        # Assess environmental stress factors
        if "weather_analysis" in self.tools:
            farmer_location = context.relevant_data["farmer_context"].location.get("coordinates", {})
            if farmer_location:
                weather_result = await self.tools["weather_analysis"].execute(
                    latitude=farmer_location.get("lat", 12.9716),
                    longitude=farmer_location.get("lon", 77.5946),
                    days_forecast=7,
                    historical_days=14
                )
                assessment["environmental_stress"] = self._analyze_weather_stress(weather_result.data)
        
        # Calculate overall health score
        assessment["overall_health_score"] = self._calculate_health_score(assessment)
        
        return assessment
    
    def _analyze_weather_stress(self, weather_data: Dict) -> Dict[str, Any]:
        """Analyze weather-induced stress factors"""
        
        current_weather = weather_data.get("current_weather", {})
        stress_factors = {
            "temperature_stress": "none",
            "water_stress": "none", 
            "humidity_stress": "none",
            "stress_score": 0
        }
        
        # Temperature stress analysis
        temp = current_weather.get("temperature", 25)
        if temp > 40:
            stress_factors["temperature_stress"] = "severe_heat"
            stress_factors["stress_score"] += 30
        elif temp > 35:
            stress_factors["temperature_stress"] = "moderate_heat"
            stress_factors["stress_score"] += 15
        elif temp < 10:
            stress_factors["temperature_stress"] = "cold_stress"
            stress_factors["stress_score"] += 20
        
        # Humidity stress
        humidity = current_weather.get("humidity", 60)
        if humidity > 90:
            stress_factors["humidity_stress"] = "high_humidity"
            stress_factors["stress_score"] += 10
        elif humidity < 30:
            stress_factors["humidity_stress"] = "low_humidity"
            stress_factors["stress_score"] += 15
        
        return stress_factors
    
    def _calculate_health_score(self, assessment: Dict) -> int:
        """Calculate overall crop health score (0-100)"""
        
        base_score = 75
        
        # NDVI contribution (satellite data)
        ndvi = assessment["vegetation_indices"].get("ndvi", {}).get("average", 0.6)
        if ndvi >= self.health_thresholds["ndvi"]["excellent"]:
            ndvi_score = 20
        elif ndvi >= self.health_thresholds["ndvi"]["good"]:
            ndvi_score = 15
        elif ndvi >= self.health_thresholds["ndvi"]["poor"]:
            ndvi_score = 10
        else:
            ndvi_score = 0
        
        # Growth rate contribution
        growth_rate = assessment["growth_status"].get("growth_progress_percent", 70) / 100
        if growth_rate >= self.health_thresholds["growth_rate"]["normal"]:
            growth_score = 15
        elif growth_rate >= self.health_thresholds["growth_rate"]["slow"]:
            growth_score = 10
        else:
            growth_score = 5
        
        # Environmental stress penalty
        stress_score = assessment["environmental_stress"].get("stress_score", 0)
        stress_penalty = min(20, stress_score)
        
        final_score = base_score + ndvi_score + growth_score - stress_penalty
        return max(0, min(100, int(final_score)))
    
    async def _analyze_nutrition_status(self, health_assessment: Dict, context: RecommendationContext) -> Dict[str, Any]:
        """🧪 Analyze crop nutrition status and deficiencies"""
        
        nutrition_analysis = {
            "nutrient_status": {},
            "deficiencies": [],
            "fertilizer_recommendations": {},
            "application_schedule": {}
        }
        
        # Get detailed nutrient analysis
        if "nutrient_analysis" in self.tools:
            # Mock soil test results - in production would come from actual soil testing
            mock_soil_test = {
                "nitrogen": 180,  # kg/ha available N
                "phosphorus": 25,  # kg/ha available P2O5
                "potassium": 150,  # kg/ha available K2O
                "ph": 6.8,
                "organic_matter": 2.2,
                "sulfur": 15,
                "zinc": 0.8,
                "boron": 0.6,
                "iron": 4.5
            }
            
            nutrient_result = await self.tools["nutrient_analysis"].execute(
                soil_test_results=mock_soil_test,
                crop_type=context.relevant_data.get("crop_type", "rice"),
                target_yield=context.relevant_data["farmer_context"].farm_details.get("target_yield", 5.0),
                field_size_ha=context.relevant_data.get("field_size", 1.0)
            )
            nutrition_analysis = nutrient_result.data
        
        # Analyze visual symptoms from health assessment
        visual_symptoms = self._detect_deficiency_symptoms(health_assessment, context)
        if visual_symptoms:
            nutrition_analysis["visual_symptoms"] = visual_symptoms
        
        return nutrition_analysis
    
    def _detect_deficiency_symptoms(self, health_assessment: Dict, context: RecommendationContext) -> List[Dict]:
        """Detect nutrient deficiency symptoms from visual observations"""
        
        symptoms = []
        
        # Check for common deficiency symptoms based on triggers
        if "yellowing_leaves" in context.triggered_by:
            symptoms.append({
                "nutrient": "nitrogen",
                "symptom": "yellowing_lower_leaves",
                "severity": "moderate",
                "recommendation": "Apply nitrogen fertilizer immediately"
            })
        
        if "stunted_growth" in context.triggered_by:
            symptoms.append({
                "nutrient": "phosphorus",
                "symptom": "poor_root_development",
                "severity": "moderate",
                "recommendation": "Apply phosphorus fertilizer and improve soil pH"
            })
        
        if "flower_drop" in context.triggered_by:
            symptoms.append({
                "nutrient": "boron",
                "symptom": "poor_flower_retention",
                "severity": "high",
                "recommendation": "Apply boron foliar spray (0.1% borax solution)"
            })
        
        return symptoms
    
    async def _assess_disease_risks(self, context: RecommendationContext) -> Dict[str, Any]:
        """🦠 Assess disease risks and current infections"""
        
        disease_assessment = {
            "current_diseases": [],
            "disease_risk_level": "low",
            "preventive_measures": [],
            "treatment_required": False
        }
        
        # Check for disease symptoms if image available
        if "disease_detection" in self.tools and context.relevant_data.get("symptoms_image"):
            disease_result = await self.tools["disease_detection"].execute(
                crop_type=context.relevant_data.get("crop_type", "rice"),
                symptoms_image=context.relevant_data["symptoms_image"],
                location=context.relevant_data["farmer_context"].location.get("state", "Karnataka"),
                environmental_conditions=context.relevant_data.get("weather", {})
            )
            
            if disease_result.data.get("disease_identified") != "unknown":
                disease_assessment["current_diseases"].append({
                    "disease": disease_result.data["disease_identified"],
                    "confidence": disease_result.data.get("confidence_score", 0),
                    "severity": disease_result.data.get("severity_level", "unknown"),
                    "treatment_options": disease_result.data.get("treatment_options", [])
                })
                disease_assessment["treatment_required"] = True
        
        # Assess environmental conditions for disease risk
        weather_stress = context.relevant_data.get("environmental_stress", {})
        if weather_stress.get("humidity_stress") == "high_humidity":
            disease_assessment["disease_risk_level"] = "high"
            disease_assessment["preventive_measures"].append({
                "measure": "Improve air circulation",
                "reason": "High humidity favors fungal diseases",
                "timing": "immediate"
            })
        
        return disease_assessment
    
    async def _develop_growth_optimization_strategy(self, health_assessment: Dict, 
                                                  nutrition_analysis: Dict, 
                                                  disease_assessment: Dict,
                                                  context: RecommendationContext) -> Dict[str, Any]:
        """🎯 Develop comprehensive growth optimization strategy"""
        
        strategy = {
            "primary_focus": "nutrition_optimization",
            "nutrition_interventions": [],
            "disease_management": [],
            "environmental_optimization": [],
            "growth_enhancement": [],
            "yield_maximization": []
        }
        
        # Nutrition-focused interventions
        deficiencies = nutrition_analysis.get("nutrient_status", {})
        for nutrient, status in deficiencies.items():
            if status.get("level") == "low":
                strategy["nutrition_interventions"].append({
                    "nutrient": nutrient,
                    "intervention": f"Apply {nutrient} fertilizer",
                    "timing": "immediate",
                    "method": "soil_application" if nutrient in ["nitrogen", "phosphorus", "potassium"] else "foliar_spray"
                })
        
        # Disease management interventions
        if disease_assessment["treatment_required"]:
            strategy["disease_management"] = [
                {
                    "action": "Apply appropriate fungicide/bactericide",
                    "timing": "within_24_hours",
                    "follow_up": "Monitor response after 3 days"
                }
            ]
        
        # Environmental stress mitigation
        stress_score = health_assessment.get("environmental_stress", {}).get("stress_score", 0)
        if stress_score > 20:
            strategy["environmental_optimization"] = [
                {
                    "issue": "Environmental stress detected",
                    "solutions": [
                        "Provide shade during extreme heat",
                        "Ensure adequate water supply",
                        "Improve drainage if waterlogged"
                    ]
                }
            ]
        
        # Growth enhancement based on stage
        crop_stage = health_assessment["growth_status"].get("current_stage", "vegetative")
        if crop_stage == "flowering":
            strategy["growth_enhancement"] = [
                {
                    "focus": "Flower and fruit development",
                    "actions": [
                        "Apply potassium and boron",
                        "Ensure consistent moisture",
                        "Monitor for flower drop"
                    ]
                }
            ]
        
        return strategy
    
    async def _create_health_intervention_plan(self, growth_strategy: Dict, 
                                             context: RecommendationContext) -> Dict[str, Any]:
        """📋 Create detailed health intervention plan"""
        
        # Prioritize interventions based on urgency
        urgent_interventions = []
        routine_interventions = []
        
        # Process nutrition interventions
        for intervention in growth_strategy.get("nutrition_interventions", []):
            if intervention["timing"] == "immediate":
                urgent_interventions.append(intervention)
            else:
                routine_interventions.append(intervention)
        
        # Add disease management if required
        urgent_interventions.extend(growth_strategy.get("disease_management", []))
        
        # Determine primary intervention
        if urgent_interventions:
            primary_intervention = f"URGENT: {urgent_interventions[0].get('action', urgent_interventions[0].get('intervention', 'Address nutrient deficiency'))}"
        elif routine_interventions:
            primary_intervention = f"Apply {routine_interventions[0].get('nutrient', 'balanced')} nutrition"
        else:
            primary_intervention = "Continue monitoring crop health"
        
        intervention_plan = {
            "primary_intervention": primary_intervention,
            "urgent_actions": urgent_interventions,
            "routine_actions": routine_interventions,
            "implementation_timeline": {
                "immediate": "0-24 hours: Address urgent deficiencies/diseases",
                "short_term": "2-7 days: Implement nutrition plan",
                "medium_term": "1-4 weeks: Monitor response and adjust",
                "long_term": "Full season: Optimize growth and yield"
            },
            "cost_estimate": {
                "fertilizers": 2000,  # INR per hectare
                "disease_treatment": 800,
                "monitoring": 500,
                "total": 3300
            },
            "success_indicators": [
                "Improved leaf color and vigor",
                "Reduced disease symptoms", 
                "Normal growth rate resumed",
                "Increased flowering/fruiting"
            ]
        }
        
        return intervention_plan
    
    def _create_health_monitoring_protocol(self, context: RecommendationContext) -> Dict[str, Any]:
        """📊 Create crop health monitoring protocol"""
        
        return {
            "monitoring_frequency": {
                "visual_inspection": "daily",
                "detailed_assessment": "weekly",
                "soil_testing": "monthly",
                "tissue_testing": "as_needed"
            },
            "key_indicators": [
                "Leaf color and texture",
                "Growth rate and vigor", 
                "Flowering/fruiting patterns",
                "Disease symptoms",
                "Pest damage",
                "Environmental stress signs"
            ],
            "measurement_methods": {
                "growth_rate": "Measure plant height weekly",
                "leaf_color": "Use chlorophyll meter if available",
                "disease_incidence": "Count affected plants per sampling area",
                "stress_symptoms": "Visual assessment with photo documentation"
            },
            "decision_thresholds": {
                "nutrient_deficiency": ">20% plants showing symptoms",
                "disease_intervention": ">5% plants affected",
                "growth_concern": "<70% expected growth rate",
                "immediate_action": ">30% plants showing stress"
            }
        }
    
    def _create_nutrition_schedule(self, nutrition_analysis: Dict, context: RecommendationContext) -> Dict[str, Any]:
        """📅 Create detailed nutrition application schedule"""
        
        crop_type = context.relevant_data.get("crop_type", "rice")
        crop_stage = context.relevant_data.get("crop_stage", "vegetative")
        
        schedule = {
            "current_stage_nutrition": {},
            "upcoming_applications": [],
            "seasonal_plan": {},
            "application_methods": {}
        }
        
        # Current stage requirements
        if crop_stage == "vegetative":
            schedule["current_stage_nutrition"] = {
                "primary_need": "Nitrogen for leaf development",
                "application": "Urea @ 25 kg/ha immediately",
                "timing": "Early morning application preferred"
            }
        elif crop_stage == "flowering":
            schedule["current_stage_nutrition"] = {
                "primary_need": "Potassium and Boron for flower development",
                "application": "K2O @ 15 kg/ha + Boron spray 0.1%",
                "timing": "Before peak flowering"
            }
        
        # Plan upcoming applications based on crop calendar
        schedule["upcoming_applications"] = [
            {
                "timing": "15 days from now",
                "fertilizer": "Balanced NPK",
                "dosage": "Based on soil test results",
                "method": "Soil application"
            },
            {
                "timing": "30 days from now", 
                "fertilizer": "Potassium supplement",
                "dosage": "10 kg K2O per hectare",
                "method": "Side dressing"
            }
        ]
        
        return schedule
    
    def _define_preventive_health_measures(self, context: RecommendationContext) -> Dict[str, Any]:
        """🛡️ Define preventive crop health measures"""
        
        return {
            "soil_health_maintenance": [
                "Maintain soil organic matter >2%",
                "Ensure proper drainage",
                "Regular soil pH monitoring",
                "Micronutrient supplementation"
            ],
            "plant_health_practices": [
                "Proper plant spacing for air circulation",
                "Regular removal of diseased plant parts",
                "Balanced nutrition to boost immunity",
                "Stress reduction through proper irrigation"
            ],
            "environmental_management": [
                "Windbreaks to reduce physical damage",
                "Mulching to maintain soil moisture",
                "Shade provision during extreme heat",
                "Drainage improvement for waterlogged areas"
            ],
            "monitoring_and_early_detection": [
                "Regular field scouting",
                "Use of diagnostic tools when available",
                "Documentation of observations",
                "Quick response to emerging issues"
            ]
        }
