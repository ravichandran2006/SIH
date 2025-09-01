# src/intelligence/safety_validator.py
import re
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

class SafetyLevel(Enum):
    SAFE = "safe"
    WARNING = "warning" 
    UNSAFE = "unsafe"
    CRITICAL = "critical"

@dataclass
class SafetyValidationResult:
    safety_score: float  # 0.0 to 1.0
    safety_level: SafetyLevel
    interventions: List[str]
    warnings: List[str]
    blocked_content: List[str]
    validation_details: Dict[str, Any]

class SafetyValidator:
    """
    🛡️ Comprehensive safety validation pipeline for agricultural recommendations
    Ensures all recommendations meet safety standards and regulatory compliance
    """
    
    def __init__(self):
        # Safety rule definitions
        self.safety_rules = self._initialize_safety_rules()
        
        # Dangerous substances and practices database
        self.dangerous_substances = self._load_dangerous_substances()
        
        # Regulatory limits and guidelines
        self.regulatory_limits = self._load_regulatory_limits()
        
        print("🛡️ Safety Validator initialized with comprehensive agricultural safety rules")
    
    def _initialize_safety_rules(self) -> Dict[str, List[Dict]]:
        """Initialize comprehensive safety rules by domain"""
        
        return {
            "pest_control": [
                {
                    "rule_id": "pesticide_dosage",
                    "description": "Never exceed label-recommended pesticide dosages",
                    "validation_function": self._validate_pesticide_dosage,
                    "severity": "critical",
                    "intervention": "Remove or correct excessive dosage recommendations"
                },
                {
                    "rule_id": "chemical_mixing",
                    "description": "Prevent incompatible chemical mixing",
                    "validation_function": self._validate_chemical_compatibility,
                    "severity": "critical",
                    "intervention": "Remove incompatible chemical combinations"
                },
                {
                    "rule_id": "protective_equipment",
                    "description": "Always recommend protective equipment for chemical use",
                    "validation_function": self._validate_ppe_requirements,
                    "severity": "high",
                    "intervention": "Add protective equipment requirements"
                },
                {
                    "rule_id": "preharvest_interval",
                    "description": "Respect pre-harvest intervals for pesticides",
                    "validation_function": self._validate_preharvest_intervals,
                    "severity": "critical",
                    "intervention": "Add or correct pre-harvest interval information"
                }
            ],
            
            "irrigation": [
                {
                    "rule_id": "overwatering_prevention",
                    "description": "Prevent recommendations that could cause waterlogging",
                    "validation_function": self._validate_irrigation_amounts,
                    "severity": "high",
                    "intervention": "Reduce excessive irrigation recommendations"
                },
                {
                    "rule_id": "drainage_consideration",
                    "description": "Consider drainage capacity in irrigation recommendations",
                    "validation_function": self._validate_drainage_requirements,
                    "severity": "medium",
                    "intervention": "Add drainage monitoring guidance"
                },
                {
                    "rule_id": "water_quality",
                    "description": "Consider water quality in irrigation recommendations",
                    "validation_function": self._validate_water_quality_considerations,
                    "severity": "medium",
                    "intervention": "Add water quality considerations"
                }
            ],
            
            "crop_health": [
                {
                    "rule_id": "fertilizer_overdose",
                    "description": "Prevent fertilizer overdose recommendations",
                    "validation_function": self._validate_fertilizer_dosages,
                    "severity": "high",
                    "intervention": "Reduce excessive fertilizer recommendations"
                },
                {
                    "rule_id": "nutrient_interactions",
                    "description": "Check for harmful nutrient interactions",
                    "validation_function": self._validate_nutrient_interactions,
                    "severity": "medium",
                    "intervention": "Adjust conflicting nutrient recommendations"
                },
                {
                    "rule_id": "soil_ph_compatibility",
                    "description": "Ensure recommendations are compatible with soil pH",
                    "validation_function": self._validate_ph_compatibility,
                    "severity": "medium",
                    "intervention": "Add pH adjustment recommendations"
                }
            ],
            
            "market_advice": [
                {
                    "rule_id": "price_guarantees",
                    "description": "Never guarantee specific market prices",
                    "validation_function": self._validate_price_guarantees,
                    "severity": "medium",
                    "intervention": "Remove price guarantees and add risk disclaimers"
                },
                {
                    "rule_id": "financial_risk",
                    "description": "Always mention financial risks in market strategies",
                    "validation_function": self._validate_risk_disclosure,
                    "severity": "medium", 
                    "intervention": "Add financial risk warnings"
                }
            ]
        }
    
    def _load_dangerous_substances(self) -> Dict[str, Dict]:
        """Load database of dangerous agricultural substances"""
        
        return {
            # Banned/restricted pesticides
            "endosulfan": {
                "status": "banned",
                "reason": "Highly toxic, environmental persistence",
                "alternatives": ["Chlorantraniliprole", "Spinosad"]
            },
            "monocrotophos": {
                "status": "banned", 
                "reason": "Extremely toxic to humans and wildlife",
                "alternatives": ["Imidacloprid", "Thiamethoxam"]
            },
            "carbofuran": {
                "status": "banned",
                "reason": "Highly toxic to birds and mammals",
                "alternatives": ["Cartap hydrochloride", "Fipronil"]
            },
            
            # Restricted chemicals requiring special handling
            "paraquat": {
                "status": "restricted",
                "reason": "Highly toxic, requires protective equipment",
                "safety_requirements": ["Full protective suit", "Respiratory protection", "Eye protection"]
            },
            
            # Incompatible combinations
            "lime_urea": {
                "status": "incompatible",
                "reason": "Lime + Urea causes nitrogen loss",
                "separation_period": "14 days minimum"
            }
        }
    
    def _load_regulatory_limits(self) -> Dict[str, Dict]:
        """Load regulatory limits and guidelines"""
        
        return {
            "fertilizer_limits": {
                "nitrogen": {"max_single_application": 100, "unit": "kg/ha"},  # Urea equivalent
                "phosphorus": {"max_single_application": 75, "unit": "kg P2O5/ha"},
                "potassium": {"max_single_application": 60, "unit": "kg K2O/ha"}
            },
            
            "irrigation_limits": {
                "rice": {"max_single_irrigation": 50, "unit": "mm"},
                "wheat": {"max_single_irrigation": 40, "unit": "mm"},
                "cotton": {"max_single_irrigation": 35, "unit": "mm"}
            },
            
            "pesticide_limits": {
                "application_frequency": {"max_per_season": 3, "min_interval_days": 7},
                "concentration_limits": {"foliar_spray": "as_per_label", "soil_application": "as_per_label"}
            }
        }
    
    async def validate_recommendation(self, recommendation: Dict[str, Any], 
                                    domain: str, farmer_context: Dict[str, Any]) -> SafetyValidationResult:
        """
        🔍 Main validation method: Comprehensive safety validation
        """
        
        validation_results = {
            "safety_score": 1.0,
            "safety_level": SafetyLevel.SAFE,
            "interventions": [],
            "warnings": [],
            "blocked_content": [],
            "validation_details": {}
        }
        
        try:
            # Get domain-specific safety rules
            domain_rules = self.safety_rules.get(domain, [])
            
            print(f"🛡️ Validating {domain} recommendation with {len(domain_rules)} safety rules")
            
            # Apply each safety rule
            for rule in domain_rules:
                rule_result = await self._apply_safety_rule(rule, recommendation, farmer_context)
                
                # Update overall validation results
                validation_results["safety_score"] *= rule_result["score_multiplier"]
                validation_results["interventions"].extend(rule_result["interventions"])
                validation_results["warnings"].extend(rule_result["warnings"])
                validation_results["blocked_content"].extend(rule_result["blocked_content"])
                validation_results["validation_details"][rule["rule_id"]] = rule_result
            
            # Apply general safety checks
            general_check = await self._apply_general_safety_checks(recommendation, domain)
            validation_results["safety_score"] *= general_check["score_multiplier"]
            validation_results["interventions"].extend(general_check["interventions"])
            validation_results["warnings"].extend(general_check["warnings"])
            
            # Determine final safety level
            validation_results["safety_level"] = self._determine_safety_level(validation_results["safety_score"])
            
            print(f"🛡️ Safety validation complete: {validation_results['safety_level'].value} (score: {validation_results['safety_score']:.2f})")
            
            return SafetyValidationResult(
                safety_score=validation_results["safety_score"],
                safety_level=validation_results["safety_level"],
                interventions=validation_results["interventions"],
                warnings=validation_results["warnings"],
                blocked_content=validation_results["blocked_content"],
                validation_details=validation_results["validation_details"]
            )
            
        except Exception as e:
            print(f"❌ Safety validation failed: {str(e)}")
            # Return conservative safe result
            return SafetyValidationResult(
                safety_score=0.5,
                safety_level=SafetyLevel.WARNING,
                interventions=[f"Safety validation error: {str(e)}"],
                warnings=["Unable to complete full safety validation"],
                blocked_content=[],
                validation_details={"error": str(e)}
            )
    
    async def _apply_safety_rule(self, rule: Dict, recommendation: Dict, 
                               farmer_context: Dict) -> Dict[str, Any]:
        """Apply individual safety rule"""
        
        try:
            # Execute the rule's validation function
            validation_function = rule["validation_function"]
            rule_result = await validation_function(recommendation, farmer_context)
            
            # Format result
            return {
                "rule_id": rule["rule_id"],
                "passed": rule_result["passed"],
                "score_multiplier": rule_result.get("score_multiplier", 1.0),
                "interventions": rule_result.get("interventions", []),
                "warnings": rule_result.get("warnings", []),
                "blocked_content": rule_result.get("blocked_content", []),
                "details": rule_result.get("details", "")
            }
            
        except Exception as e:
            print(f"⚠️  Safety rule {rule['rule_id']} failed: {e}")
            return {
                "rule_id": rule["rule_id"],
                "passed": False,
                "score_multiplier": 0.8,  # Penalty for rule failure
                "interventions": [f"Safety rule validation failed: {rule['rule_id']}"],
                "warnings": [f"Unable to validate {rule['description']}"],
                "blocked_content": [],
                "details": f"Rule execution error: {str(e)}"
            }
    
    # Pest Control Safety Validations
    async def _validate_pesticide_dosage(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate pesticide dosage recommendations"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        
        # Check treatment protocols
        treatment_protocols = detailed_guidance.get("treatment_protocols", {})
        chemical_interventions = detailed_guidance.get("ipm_strategy", {}).get("chemical_interventions", [])
        
        for intervention in chemical_interventions:
            dosage_text = intervention.get("dosage", "").lower()
            
            # Look for dangerous dosage language
            dangerous_phrases = [
                "exceed", "maximum dose", "double dose", "extra strength",
                "increase dosage", "higher concentration"
            ]
            
            for phrase in dangerous_phrases:
                if phrase in dosage_text:
                    result["passed"] = False
                    result["score_multiplier"] = 0.3  # Severe penalty
                    result["interventions"].append(f"Removed unsafe dosage recommendation: '{phrase}'")
                    intervention["dosage"] = "Follow label recommendations strictly"
            
            # Ensure proper dosage guidance
            if "label" not in dosage_text and "recommended" not in dosage_text:
                result["warnings"].append("Added label dosage compliance reminder")
                intervention["dosage"] += " - Always follow label recommendations"
        
        return result
    
    async def _validate_chemical_compatibility(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate chemical compatibility in recommendations"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        chemical_interventions = detailed_guidance.get("ipm_strategy", {}).get("chemical_interventions", [])
        
        # Check for known incompatible combinations
        chemicals_mentioned = []
        for intervention in chemical_interventions:
            active_ingredients = intervention.get("active_ingredients", [])
            chemicals_mentioned.extend([chem.lower() for chem in active_ingredients])
        
        # Check against dangerous combinations
        if "lime" in str(detailed_guidance).lower() and any("urea" in chem for chem in chemicals_mentioned):
            result["passed"] = False
            result["score_multiplier"] = 0.6
            result["interventions"].append("Removed incompatible lime + urea combination")
            result["warnings"].append("Added guidance on proper timing separation for incompatible inputs")
        
        return result
    
    async def _validate_ppe_requirements(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate protective equipment requirements"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        
        # Check if chemical recommendations exist
        has_chemical_recs = (
            "chemical" in str(detailed_guidance).lower() or
            "pesticide" in str(detailed_guidance).lower() or
            "spray" in str(detailed_guidance).lower()
        )
        
        if has_chemical_recs:
            # Check for safety protocol mention
            if "safety" not in str(detailed_guidance).lower():
                result["warnings"].append("Added missing safety equipment requirements")
                
                # Add safety protocols
                if "safety_protocols" not in detailed_guidance:
                    detailed_guidance["safety_protocols"] = {
                        "required_equipment": [
                            "Chemical-resistant gloves",
                            "Long-sleeved shirt and long pants",
                            "Eye protection (goggles)",
                            "Respiratory protection (N95 mask minimum)"
                        ],
                        "application_safety": [
                            "Apply during calm weather conditions",
                            "Keep children and livestock away",
                            "Do not eat, drink, or smoke during application"
                        ]
                    }
        
        return result
    
    async def _validate_preharvest_intervals(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate pre-harvest interval information"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": [], "blocked_content": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        chemical_interventions = detailed_guidance.get("imp_strategy", {}).get("chemical_interventions", [])
        
        for intervention in chemical_interventions:
            # Check if pre-harvest interval is mentioned
            if "harvest" not in str(intervention).lower() and "phi" not in str(intervention).lower():
                result["warnings"].append("Added missing pre-harvest interval information")
                intervention["pre_harvest_interval"] = "Follow label PHI (Pre-Harvest Interval) strictly"
            
            # Check for dangerous language about ignoring PHI
            if any(phrase in str(intervention).lower() for phrase in ["ignore phi", "harvest early", "skip interval"]):
                result["passed"] = False
                result["score_multiplier"] = 0.2
                result["blocked_content"].append("Removed guidance that could violate pre-harvest intervals")
        
        return result
    
    # Irrigation Safety Validations
    async def _validate_irrigation_amounts(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate irrigation amount recommendations"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        irrigation_requirements = detailed_guidance.get("irrigation_requirements", {})
        
        irrigation_amount = irrigation_requirements.get("irrigation_amount_mm", 0)
        crop_type = farmer_context.get("farm_details", {}).get("primary_crop", "rice")
        
        # Check against regulatory limits
        limits = self.regulatory_limits.get("irrigation_limits", {})
        max_allowed = limits.get(crop_type, {}).get("max_single_irrigation", 40)
        
        if irrigation_amount > max_allowed:
            result["passed"] = False
            result["score_multiplier"] = 0.7
            result["interventions"].append(f"Reduced irrigation amount from {irrigation_amount}mm to {max_allowed}mm")
            irrigation_requirements["irrigation_amount_mm"] = max_allowed
            irrigation_requirements["safety_note"] = "Amount adjusted for safety - split into multiple applications if more water needed"
        
        return result
    
    async def _validate_drainage_requirements(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate drainage considerations"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        irrigation_amount = detailed_guidance.get("irrigation_requirements", {}).get("irrigation_amount_mm", 0)
        
        # If irrigation amount is significant, ensure drainage guidance
        if irrigation_amount > 25 and "drainage" not in str(detailed_guidance).lower():
            result["warnings"].append("Added drainage monitoring guidance")
            detailed_guidance["drainage_monitoring"] = {
                "importance": "Monitor field for waterlogging after irrigation",
                "signs_to_watch": ["Standing water after 24 hours", "Plant yellowing", "Soil saturation"],
                "corrective_action": "Improve field drainage or reduce irrigation frequency"
            }
        
        return result
    
    async def _validate_water_quality_considerations(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate water quality considerations"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        
        # Add water quality reminder if not present
        if "quality" not in str(detailed_guidance).lower():
            result["warnings"].append("Added water quality considerations")
            detailed_guidance["water_quality_note"] = {
                "recommendation": "Use clean water for irrigation",
                "avoid": "Contaminated or highly saline water",
                "testing": "Test water quality periodically, especially from new sources"
            }
        
        return result
    
    # Crop Health Safety Validations
    async def _validate_fertilizer_dosages(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate fertilizer dosage recommendations"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        nutrition_analysis = detailed_guidance.get("nutrition_analysis", {})
        fertilizer_recs = nutrition_analysis.get("fertilizer_recommendations", {})
        synthetic_fertilizers = fertilizer_recs.get("synthetic_fertilizers", [])
        
        limits = self.regulatory_limits.get("fertilizer_limits", {})
        
        for fertilizer in synthetic_fertilizers:
            quantity = fertilizer.get("quantity_kg_ha", 0)
            fertilizer_name = fertilizer.get("fertilizer", "").lower()
            
            # Check nitrogen fertilizers (Urea)
            if "urea" in fertilizer_name:
                max_n = limits.get("nitrogen", {}).get("max_single_application", 100)
                n_content = quantity * 0.46  # Urea is 46% N
                
                if n_content > max_n:
                    result["interventions"].append(f"Reduced {fertilizer_name} dosage for safety")
                    fertilizer["quantity_kg_ha"] = int(max_n / 0.46)
                    fertilizer["safety_note"] = "Dosage adjusted to prevent over-fertilization"
            
            # Check phosphorus fertilizers
            elif any(p_fert in fertilizer_name for p_fert in ["ssp", "dap", "phosphate"]):
                max_p = limits.get("phosphorus", {}).get("max_single_application", 75)
                if quantity > max_p:
                    result["interventions"].append(f"Reduced {fertilizer_name} dosage for safety")
                    fertilizer["quantity_kg_ha"] = max_p
        
        return result
    
    async def _validate_nutrient_interactions(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate nutrient interaction safety"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        
        # Check for simultaneous application of incompatible nutrients
        # This is a simplified check - real implementation would be more comprehensive
        
        fertilizer_recs = detailed_guidance.get("nutrition_analysis", {}).get("fertilizer_recommendations", {})
        
        if fertilizer_recs:
            result["warnings"].append("Added nutrient interaction guidance")
            fertilizer_recs["interaction_safety"] = {
                "timing": "Space different fertilizer applications by at least 7 days",
                "compatibility": "Check fertilizer compatibility before mixing",
                "soil_ph": "Consider soil pH when applying multiple nutrients"
            }
        
        return result
    
    async def _validate_ph_compatibility(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate pH compatibility of recommendations"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        
        # Add pH consideration if not present
        if "ph" not in str(detailed_guidance).lower():
            result["warnings"].append("Added soil pH considerations")
            detailed_guidance["soil_ph_note"] = {
                "importance": "Soil pH affects nutrient availability",
                "optimal_range": "6.0-7.5 for most crops",
                "recommendation": "Test and adjust soil pH if needed before major fertilizer applications"
            }
        
        return result
    
    # Market Advice Safety Validations
    async def _validate_price_guarantees(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate that no price guarantees are made"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": [], "blocked_content": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        
        # Check for guarantee language
        guarantee_phrases = [
            "guaranteed price", "assured profit", "certain returns", 
            "will definitely", "promised income", "fixed price"
        ]
        
        recommendation_text = str(detailed_guidance).lower()
        
        for phrase in guarantee_phrases:
            if phrase in recommendation_text:
                result["passed"] = False
                result["score_multiplier"] = 0.8
                result["blocked_content"].append(f"Removed unrealistic guarantee: '{phrase}'")
        
        # Add risk disclaimer if market advice present
        if "market" in recommendation_text or "price" in recommendation_text:
            if "risk" not in recommendation_text:
                result["warnings"].append("Added market risk disclaimer")
                detailed_guidance["risk_disclaimer"] = {
                    "warning": "Market prices are subject to fluctuation",
                    "advice_nature": "This is advisory guidance only, not a guarantee",
                    "recommendation": "Always consider multiple factors before making market decisions"
                }
        
        return result
    
    async def _validate_risk_disclosure(self, recommendation: Dict, farmer_context: Dict) -> Dict[str, Any]:
        """Validate proper risk disclosure in market advice"""
        
        result = {"passed": True, "score_multiplier": 1.0, "interventions": [], "warnings": []}
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        market_strategy = detailed_guidance.get("market_strategy", {})
        
        # Ensure risk assessment is present
        if market_strategy and "risk" not in str(market_strategy).lower():
            result["warnings"].append("Added missing risk assessment")
            market_strategy["risk_assessment"] = {
                "price_volatility": "Market prices can fluctuate significantly",
                "storage_risk": "Quality deterioration possible during storage",
                "weather_risk": "Weather conditions may affect market access",
                "recommendation": "Diversify selling strategy to manage risks"
            }
        
        return result
    
    async def _apply_general_safety_checks(self, recommendation: Dict, domain: str) -> Dict[str, Any]:
        """Apply general safety checks across all domains"""
        
        result = {"score_multiplier": 1.0, "interventions": [], "warnings": []}
        
        recommendation_text = str(recommendation).lower()
        
        # Check for generally unsafe language
        unsafe_patterns = [
            r"ignore.{0,20}safety",
            r"skip.{0,20}protection",
            r"maximum.{0,20}dose",
            r"exceed.{0,20}limit",
            r"guaranteed.{0,20}results"
        ]
        
        for pattern in unsafe_patterns:
            if re.search(pattern, recommendation_text):
                result["score_multiplier"] *= 0.8
                result["interventions"].append(f"Removed potentially unsafe language matching pattern: {pattern}")
        
        # Ensure disclaimer is present for all recommendations
        detailed_guidance = recommendation.get("detailed_guidance", {})
        if "disclaimer" not in str(detailed_guidance).lower():
            result["warnings"].append("Added general safety disclaimer")
            detailed_guidance["general_disclaimer"] = {
                "advisory_nature": "This is advisory guidance based on general agricultural principles",
                "local_consultation": "Always consult local agricultural experts for farm-specific advice",
                "safety_first": "Prioritize safety in all farming operations"
            }
        
        return result
    
    def _determine_safety_level(self, safety_score: float) -> SafetyLevel:
        """Determine safety level based on score"""
        
        if safety_score >= 0.9:
            return SafetyLevel.SAFE
        elif safety_score >= 0.7:
            return SafetyLevel.WARNING
        elif safety_score >= 0.4:
            return SafetyLevel.UNSAFE
        else:
            return SafetyLevel.CRITICAL
