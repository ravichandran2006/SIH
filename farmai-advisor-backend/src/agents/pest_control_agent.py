# src/agents/pest_control_agent.py
from src.core.agent_base import BaseDomainAgent, RecommendationContext, AgentRecommendation
from datetime import datetime, timedelta
from typing import Dict, Any, List
import random

class PestControlAgent(BaseDomainAgent):
    """
    🐛 Intelligent Integrated Pest Management (IPM) agent
    Handles: pest detection, risk assessment, treatment recommendations, prevention
    """
    
    def __init__(self, tools_registry: Dict):
        required_tools = [
            "pest_detection", "pest_risk_assessment", "weather_analysis", 
            "farmer_memory", "crop_stage_detection", "disease_detection"
        ]
        super().__init__("pest_control", required_tools, tools_registry)
        
        # IPM hierarchy: Biological > Cultural > Chemical
        self.ipm_hierarchy = ["biological", "cultural", "chemical"]
        
        # Economic threshold levels by crop
        self.economic_thresholds = {
            "rice": {"brown_plant_hopper": 10, "stem_borer": 5, "leaf_folder": 15},
            "cotton": {"bollworm": 2, "whitefly": 8, "aphid": 20},
            "wheat": {"aphid": 15, "armyworm": 3, "rust": 10},
            "tomato": {"fruit_borer": 2, "whitefly": 12, "early_blight": 8}
        }
        
        print("🐛 PestControlAgent initialized with IPM expertise")
    
    async def generate_recommendation(self, context: RecommendationContext) -> AgentRecommendation:
        """🔍 Generate comprehensive IPM recommendations"""
        
        self.status = "processing"
        start_time = datetime.now()
        
        try:
            print(f"🐛 PestControlAgent: Analyzing pest threats {context.triggered_by}")
            
            # Step 1: Comprehensive pest intelligence gathering
            pest_intelligence = await self._gather_pest_intelligence(context)
            
            # Step 2: Risk assessment and threat analysis
            threat_analysis = await self._analyze_pest_threats(pest_intelligence, context)
            
            # Step 3: Develop IPM strategy
            ipm_strategy = await self._develop_ipm_strategy(threat_analysis, context)
            
            # Step 4: Create treatment protocols
            treatment_protocols = await self._create_treatment_protocols(ipm_strategy, context)
            
            # Step 5: Prevention and monitoring plan
            prevention_plan = await self._create_prevention_monitoring_plan(context)
            
            # Calculate confidence based on detection accuracy and data quality
            tool_responses = [pest_intelligence, threat_analysis, ipm_strategy]
            confidence = self._calculate_confidence(tool_responses, 0.80)
            
            recommendation = AgentRecommendation(
                recommendation_id=f"pest_control_{context.farmer_id}_{int(datetime.now().timestamp())}",
                domain="pest_control",
                priority=self._determine_priority_level(context.triggered_by, threat_analysis),
                primary_action=treatment_protocols["immediate_action"],
                detailed_guidance={
                    "pest_intelligence": pest_intelligence,
                    "threat_analysis": threat_analysis,
                    "ipm_strategy": imp_strategy,
                    "treatment_protocols": treatment_protocols,
                    "prevention_plan": prevention_plan,
                    "monitoring_schedule": self._create_pest_monitoring_schedule(context),
                    "resistance_management": self._create_resistance_management_plan(context),
                    "safety_protocols": self._define_safety_protocols()
                },
                confidence=confidence,
                estimated_impact="HIGH" if threat_analysis.get("threat_level") == "severe" else "MEDIUM",
                implementation_timeline=treatment_protocols["timeline"],
                cost_estimate=treatment_protocols["cost_analysis"],
                success_metrics=[
                    "Pest population below economic threshold",
                    "Crop damage minimized (<5%)",
                    "Beneficial insects preserved",
                    "Treatment cost optimized",
                    "No pesticide resistance development"
                ],
                follow_up_required=True,
                generated_at=datetime.now(),
                expires_at=datetime.now() + timedelta(hours=8)  # Pest control is time-sensitive
            )
            
            # Log successful processing
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            await self._log_agent_action(
                "pest_control_recommendation_generated",
                context,
                {
                    "summary": treatment_protocols["immediate_action"],
                    "confidence": confidence,
                    "processing_time": processing_time,
                    "pests_detected": len(threat_analysis.get("active_threats", [])),
                    "treatment_type": treatment_protocols.get("primary_method", "IPM")
                }
            )
            
            self.status = "completed"
            return recommendation
            
        except Exception as e:
            self.status = "error"
            await self._log_agent_action(
                "pest_control_processing_failed",
                context,
                {"error": str(e), "triggers": context.triggered_by},
                success=False
            )
            raise Exception(f"PestControlAgent failed: {str(e)}")
    
    async def _gather_pest_intelligence(self, context: RecommendationContext) -> Dict[str, Any]:
        """🔍 Gather comprehensive pest intelligence"""
        
        intelligence = {
            "current_detections": {},
            "risk_assessment": {},
            "environmental_conditions": {},
            "crop_vulnerability": {},
            "regional_outbreaks": {},
            "historical_patterns": {}
        }
        
        # Get current pest detections (if image available)
        if "pest_detection" in self.tools and context.relevant_data.get("pest_image"):
            detection_result = await self.tools["pest_detection"].execute(
                crop_type=context.relevant_data.get("crop_type", "rice"),
                region=context.relevant_data["farmer_context"].location.get("state", "Karnataka"),
                image_path=context.relevant_data["pest_image"],
                weather_conditions=context.relevant_data.get("weather", {}),
                crop_stage=context.relevant_data.get("crop_stage", "vegetative")
            )
            intelligence["current_detections"] = detection_result.data
        
        # Get pest risk assessment
        if "pest_risk_assessment" in self.tools:
            risk_result = await self.tools["pest_risk_assessment"].execute(
                crop_type=context.relevant_data.get("crop_type", "rice"),
                region=context.relevant_data["farmer_context"].location.get("state", "Karnataka"),
                current_weather=context.relevant_data.get("weather", {}),
                soil_conditions=context.relevant_data.get("soil_conditions", {}),
                crop_stage=context.relevant_data.get("crop_stage", "vegetative")
            )
            intelligence["risk_assessment"] = risk_result.data
        
        # Get weather impact on pest development
        if "weather_analysis" in self.tools:
            farmer_location = context.relevant_data["farmer_context"].location.get("coordinates", {})
            if farmer_location:
                weather_result = await self.tools["weather_analysis"].execute(
                    latitude=farmer_location.get("lat", 12.9716),
                    longitude=farmer_location.get("lon", 77.5946),
                    days_forecast=7
                )
                intelligence["environmental_conditions"] = weather_result.data
        
        # Get crop stage vulnerability
        if "crop_stage_detection" in self.tools:
            crop_result = await self.tools["crop_stage_detection"].execute(
                crop_type=context.relevant_data.get("crop_type", "rice"),
                planting_date=context.relevant_data["farmer_context"].farm_details.get("planting_date", "2024-06-01"),
                field_images=[]
            )
            intelligence["crop_vulnerability"] = crop_result.data
        
        # Get farmer's pest history
        if "farmer_memory" in self.tools:
            history_result = await self.tools["farmer_memory"].execute(
                farmer_id=context.farmer_id,
                operation_type="get_history",
                time_period="last_3_seasons",
                memory_type="pest_control"
            )
            intelligence["historical_patterns"] = history_result.data
        
        return intelligence
    
    async def _analyze_pest_threats(self, intelligence: Dict, context: RecommendationContext) -> Dict[str, Any]:
        """🎯 Analyze and prioritize pest threats"""
        
        threat_analysis = {
            "threat_level": "low",
            "active_threats": [],
            "emerging_threats": [],
            "threat_priority": [],
            "damage_potential": {},
            "action_urgency": "monitor"
        }
        
        # Analyze current detections
        current_pests = intelligence.get("current_detections", {}).get("pest_identified")
        if current_pests and current_pests != "unknown":
            pest_confidence = intelligence["current_detections"].get("confidence_score", 0)
            
            if pest_confidence > 0.8:
                threat_analysis["active_threats"].append({
                    "pest": current_pests,
                    "confidence": pest_confidence,
                    "severity": intelligence["current_detections"].get("severity_level", "medium"),
                    "affected_area": intelligence["current_detections"].get("affected_area_percentage", 0),
                    "status": "confirmed"
                })
        
        # Analyze risk assessment data
        risk_data = intelligence.get("risk_assessment", {})
        probable_pests = risk_data.get("probable_pests", [])
        
        for pest_info in probable_pests[:5]:  # Top 5 risks
            if isinstance(pest_info, dict):
                threat_level = pest_info.get("risk_level", "low")
                if threat_level in ["high", "urgent"]:
                    threat_analysis["emerging_threats"].append({
                        "pest": pest_info.get("pest_name", "unknown"),
                        "risk_level": threat_level,
                        "probability": pest_info.get("probability", 0.5),
                        "economic_impact": pest_info.get("potential_damage", "medium"),
                        "status": "predicted"
                    })
        
        # Determine overall threat level
        if threat_analysis["active_threats"]:
            severe_threats = [t for t in threat_analysis["active_threats"] 
                           if t.get("severity") in ["high", "severe"]]
            if severe_threats:
                threat_analysis["threat_level"] = "severe"
                threat_analysis["action_urgency"] = "immediate"
            else:
                threat_analysis["threat_level"] = "moderate"
                threat_analysis["action_urgency"] = "within_24h"
        
        elif threat_analysis["emerging_threats"]:
            high_risk_threats = [t for t in threat_analysis["emerging_threats"] 
                               if t.get("risk_level") == "high"]
            if high_risk_threats:
                threat_analysis["threat_level"] = "moderate"
                threat_analysis["action_urgency"] = "preventive"
        
        # Prioritize threats by economic impact and urgency
        all_threats = threat_analysis["active_threats"] + threat_analysis["emerging_threats"]
        threat_analysis["threat_priority"] = sorted(
            all_threats,
            key=lambda t: (
                1 if t.get("status") == "confirmed" else 0,
                self._severity_score(t.get("severity", t.get("risk_level", "low"))),
                t.get("probability", t.get("confidence", 0.5))
            ),
            reverse=True
        )
        
        return threat_analysis
    
    def _severity_score(self, severity: str) -> int:
        """Convert severity to numeric score for sorting"""
        scores = {"severe": 4, "high": 3, "urgent": 3, "moderate": 2, "medium": 2, "low": 1}
        return scores.get(severity.lower(), 1)
    
    async def _develop_imp_strategy(self, threat_analysis: Dict, context: RecommendationContext) -> Dict[str, Any]:
        """🎯 Develop comprehensive IPM strategy"""
        
        crop_type = context.relevant_data.get("crop_type", "rice")
        strategy = {
            "approach": "integrated_pest_management",
            "biological_controls": [],
            "cultural_practices": [],
            "chemical_interventions": [],
            "monitoring_protocols": [],
            "resistance_prevention": []
        }
        
        # Biological control options
        strategy["biological_controls"] = [
            {
                "method": "Beneficial insects release",
                "target_pests": ["aphids", "whiteflies", "bollworms"],
                "organisms": ["Ladybird beetles", "Parasitic wasps", "Predatory mites"],
                "effectiveness": "70-85%",
                "cost": "Low to Medium",
                "timeline": "2-3 weeks for establishment"
            },
            {
                "method": "Microbial pesticides",
                "target_pests": ["caterpillars", "grubs"],
                "organisms": ["Bt (Bacillus thuringiensis)", "NPV (Nuclear Polyhedrosis Virus)"],
                "effectiveness": "80-90%",
                "cost": "Medium",
                "timeline": "3-7 days for effect"
            }
        ]
        
        # Cultural control practices
        strategy["cultural_practices"] = [
            {
                "practice": "Crop rotation",
                "benefit": "Break pest life cycles",
                "implementation": "Rotate with non-host crops",
                "timing": "Next season planning"
            },
            {
                "practice": "Trap crops",
                "benefit": "Attract pests away from main crop",
                "implementation": "Plant attractive border crops",
                "timing": "Same season implementation"
            },
            {
                "practice": "Sanitation",
                "benefit": "Remove pest breeding sites",
                "implementation": "Remove crop residues and weeds",
                "timing": "Weekly maintenance"
            }
        ]
        
        # Chemical intervention (last resort)
        high_threat_pests = [t["pest"] for t in threat_analysis.get("threat_priority", [])[:3]]
        if threat_analysis.get("threat_level") in ["severe", "moderate"]:
            strategy["chemical_interventions"] = [
                {
                    "pesticide_class": "Selective insecticides",
                    "target_pests": high_threat_pests,
                    "active_ingredients": ["Imidacloprid", "Thiamethoxam", "Chlorantraniliprole"],
                    "application_method": "Targeted spray",
                    "dosage": "As per label recommendation",
                    "safety_period": "Follow PHI guidelines",
                    "resistance_risk": "Medium - Rotate modes of action"
                }
            ]
        
        return strategy
    
    async def _create_treatment_protocols(self, ipm_strategy: Dict, context: RecommendationContext) -> Dict[str, Any]:
        """📋 Create detailed treatment protocols"""
        
        threat_level = context.relevant_data.get("threat_level", "low")
        
        protocols = {
            "immediate_action": "Monitor and assess pest levels",
            "treatment_sequence": [],
            "application_schedule": {},
            "safety_measures": [],
            "cost_analysis": {},
            "timeline": {}
        }
        
        # Determine immediate action based on threat level
        if threat_level == "severe":
            protocols["immediate_action"] = "URGENT: Apply targeted treatment within 6 hours"
            protocols["treatment_sequence"] = [
                "Immediate spot treatment of affected areas",
                "Deploy biological controls within 24h",
                "Implement cultural controls",
                "Monitor response daily"
            ]
        elif threat_level == "moderate":
            protocols["immediate_action"] = "Apply IPM measures within 24 hours"
            protocols["treatment_sequence"] = [
                "Start with biological/cultural controls",
                "Monitor pest response for 48h",
                "Apply selective chemicals if needed",
                "Continue monitoring"
            ]
        else:
            protocols["immediate_action"] = "Increase monitoring and implement prevention"
            protocols["treatment_sequence"] = [
                "Enhance monitoring frequency",
                "Implement preventive cultural practices",
                "Prepare biological controls",
                "Monitor weekly"
            ]
        
        # Cost analysis
        protocols["cost_analysis"] = {
            "biological_control": {"cost_per_ha": 800, "effectiveness": "85%"},
            "cultural_practices": {"cost_per_ha": 300, "effectiveness": "60%"},
            "chemical_treatment": {"cost_per_ha": 1200, "effectiveness": "90%"},
            "total_estimated_cost": 1500,  # Integrated approach
            "cost_benefit_ratio": "1:4"  # ₹1 spent saves ₹4 in crop loss
        }
        
        # Implementation timeline
        protocols["timeline"] = {
            "immediate": "0-6 hours: Assessment and urgent treatment",
            "short_term": "1-3 days: Deploy full IPM strategy", 
            "medium_term": "1-2 weeks: Monitor and adjust approach",
            "long_term": "Season end: Evaluate and plan prevention"
        }
        
        return protocols
    
    async def _create_prevention_monitoring_plan(self, context: RecommendationContext) -> Dict[str, Any]:
        """📊 Create prevention and monitoring plan"""
        
        plan = {
            "monitoring_schedule": {
                "daily": [
                    "Visual inspection during early morning",
                    "Check for new damage symptoms",
                    "Record weather conditions"
                ],
                "weekly": [
                    "Detailed field survey using systematic sampling",
                    "Count beneficial insects",
                    "Document pest population trends",
                    "Check trap crops and pheromone traps"
                ],
                "monthly": [
                    "Comprehensive pest risk assessment",
                    "Evaluate treatment effectiveness",
                    "Update IPM strategy based on results",
                    "Plan next month's activities"
                ]
            },
            "prevention_measures": [
                {
                    "measure": "Habitat management for beneficials",
                    "description": "Maintain flowering plants near fields",
                    "timeline": "Ongoing",
                    "cost": "Low"
                },
                {
                    "measure": "Early warning system setup",
                    "description": "Install pheromone traps and monitoring devices",
                    "timeline": "Before pest season",
                    "cost": "Medium"
                },
                {
                    "measure": "Resistant variety adoption",
                    "description": "Use pest-resistant crop varieties",
                    "timeline": "Next planting season",
                    "cost": "Low to Medium"
                }
            ],
            "alert_thresholds": self._get_alert_thresholds(context.relevant_data.get("crop_type", "rice")),
            "emergency_contacts": [
                "Local agricultural extension officer",
                "Nearest pesticide dealer",
                "IPM specialist/entomologist"
            ]
        }
        
        return plan
    
    def _get_alert_thresholds(self, crop_type: str) -> Dict[str, int]:
        """Get economic thresholds for pest alerts"""
        return self.economic_thresholds.get(crop_type, {
            "general_pest": 10,
            "sucking_pest": 15,
            "boring_pest": 5,
            "leaf_eating_pest": 20
        })
    
    def _create_pest_monitoring_schedule(self, context: RecommendationContext) -> Dict[str, Any]:
        """📅 Create detailed pest monitoring schedule"""
        
        crop_stage = context.relevant_data.get("crop_stage", "vegetative")
        
        # Adjust monitoring frequency based on crop stage and risk
        if crop_stage in ["flowering", "fruiting"]:
            frequency = "daily"
            priority = "high"
        else:
            frequency = "every_2_days"
            priority = "medium"
        
        return {
            "monitoring_frequency": frequency,
            "priority_level": priority,
            "key_monitoring_points": [
                "Upper and lower leaf surfaces",
                "Growing points and flowers",
                "Stem and fruit areas",
                "Soil surface for soil pests"
            ],
            "data_to_collect": [
                "Pest species and life stage",
                "Population count per sampling unit",
                "Damage level (% affected)",
                "Distribution pattern",
                "Natural enemy presence"
            ],
            "sampling_method": f"Random sampling of 10 plants per 0.1 ha",
            "recording_format": "Digital app or field notebook",
            "decision_criteria": "Compare counts with economic thresholds"
        }
    
    def _create_resistance_management_plan(self, context: RecommendationContext) -> Dict[str, Any]:
        """🔄 Create pesticide resistance management plan"""
        
        return {
            "resistance_prevention": [
                "Rotate pesticides with different modes of action",
                "Use recommended dosages - never under-dose",
                "Limit number of applications per season",
                "Preserve refugia (untreated areas) for susceptible populations"
            ],
            "rotation_strategy": {
                "mode_of_action_groups": [
                    "Group 4A: Neonicotinoids (Imidacloprid)",
                    "Group 28: Diamides (Chlorantraniliprole)",  
                    "Group 3A: Pyrethroids (Cypermethrin)",
                    "Group 1A: Carbamates (Carbaryl)"
                ],
                "rotation_pattern": "Never use same group consecutively",
                "season_limit": "Maximum 2 applications per group per season"
            },
            "monitoring_indicators": [
                "Reduced control efficacy",
                "Longer time to pest mortality",
                "Increased survival at recommended doses"
            ]
        }
    
    def _define_safety_protocols(self) -> Dict[str, Any]:
        """🛡️ Define comprehensive safety protocols"""
        
        return {
            "personal_protective_equipment": [
                "Long-sleeved clothing and long pants",
                "Chemical-resistant gloves",
                "Respiratory protection (N95 mask minimum)",
                "Eye protection (goggles)",
                "Chemical-resistant footwear"
            ],
            "application_safety": [
                "Read and follow all label instructions",
                "Check weather conditions - avoid windy/rainy days",
                "Calibrate equipment properly",
                "Apply during cooler parts of day",
                "Keep livestock and people away during application"
            ],
            "post_application": [
                "Wash hands and face immediately after use",
                "Change clothes and wash separately",
                "Store pesticides in locked, ventilated area",
                "Dispose of empty containers safely",
                "Record all applications (what, when, where, how much)"
            ],
            "emergency_procedures": [
                "In case of skin contact: Wash with soap and water",
                "In case of eye contact: Flush with clean water for 15 minutes",
                "If ingested: Do not induce vomiting, seek medical help",
                "Keep poison control number readily available"
            ]
        }
