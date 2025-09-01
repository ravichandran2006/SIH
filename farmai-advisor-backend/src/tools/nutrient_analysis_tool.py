# src/tools/nutrient_analysis_tool.py
import os
from src.core.base_tool import BaseTool
from typing import Dict, Any, List

class NutrientAnalysisTool(BaseTool):
    def __init__(self):
        super().__init__("NutrientAnalysisTool")
        self.required_params = ["soil_test_results", "crop_type", "target_yield"]
        self.optional_params = ["field_size_ha", "soil_type", "previous_fertilizer", "organic_matter"]
        
    async def _fetch_real_data(self, soil_test_results: Dict, crop_type: str, 
                             target_yield: float, **kwargs) -> Dict[str, Any]:
        """
        Analyze soil test results and provide nutrient recommendations
        """
        field_size_ha = kwargs.get("field_size_ha", 1.0)
        soil_type = kwargs.get("soil_type", "loamy")
        previous_fertilizer = kwargs.get("previous_fertilizer", {})
        
        try:
            # Step 1: Parse and validate soil test results
            nutrient_status = await self._analyze_soil_nutrients(soil_test_results)
            
            # Step 2: Get crop-specific nutrient requirements
            crop_requirements = await self._get_crop_nutrient_requirements(crop_type, target_yield)
            
            # Step 3: Calculate nutrient deficiencies/excesses
            nutrient_balance = await self._calculate_nutrient_balance(
                nutrient_status, crop_requirements, previous_fertilizer
            )
            
            # Step 4: Generate fertilizer recommendations
            fertilizer_recommendations = await self._generate_fertilizer_recommendations(
                nutrient_balance, field_size_ha, soil_type, crop_type
            )
            
            # Step 5: Include organic alternatives
            organic_options = await self._get_organic_alternatives(
                nutrient_balance, field_size_ha
            )
            
            return {
                "nutrient_status": nutrient_status,
                "crop_requirements": crop_requirements,
                "nutrient_balance": nutrient_balance,
                "fertilizer_recommendations": fertilizer_recommendations,
                "organic_alternatives": organic_options,
                "application_timing": self._get_application_timing(crop_type, nutrient_balance),
                "cost_analysis": self._calculate_fertilizer_costs(
                    fertilizer_recommendations, field_size_ha
                ),
                "environmental_impact": self._assess_environmental_impact(
                    fertilizer_recommendations, soil_type
                ),
                "soil_health_indicators": {
                    "ph_status": self._interpret_ph(soil_test_results.get("ph", 7.0)),
                    "organic_matter_status": self._interpret_om(soil_test_results.get("organic_matter", 2.0)),
                    "cec_status": self._interpret_cec(soil_test_results.get("cec", 15)),
                    "salinity_status": self._interpret_salinity(soil_test_results.get("ec", 0.5))
                },
                "monitoring_schedule": self._create_monitoring_schedule(crop_type),
                "data_source": "nutrient_analysis_engine"
            }
            
        except Exception as e:
            # Fallback to government soil health card database if available
            try:
                soil_health_api = "https://api.data.gov.in/resource/soil-health-cards"
                gov_api_key = os.getenv("INDIA_GOV_API_KEY")
                
                if gov_api_key:
                    response = await self._make_api_request(
                        url=soil_health_api,
                        params={
                            "api-key": gov_api_key,
                            "filters[crop]": crop_type,
                            "filters[soil_type]": soil_type
                        }
                    )
                    
                    return {
                        "nutrient_status": "government_database_lookup",
                        "fertilizer_recommendations": response.get("recommendations", []),
                        "data_source": "soil_health_card_database"
                    }
                    
            except Exception as e2:
                raise Exception(f"Nutrient analysis failed. Engine: {str(e)}, Gov DB: {str(e2)}")
    
    async def _analyze_soil_nutrients(self, soil_test: Dict) -> Dict[str, Any]:
        """Analyze and interpret soil test results"""
        
        # Extract key nutrients
        nutrients = {
            "nitrogen": soil_test.get("nitrogen", 0),  # kg/ha available N
            "phosphorus": soil_test.get("phosphorus", 0),  # kg/ha available P2O5
            "potassium": soil_test.get("potassium", 0),  # kg/ha available K2O
            "sulfur": soil_test.get("sulfur", 0),
            "zinc": soil_test.get("zinc", 0),  # ppm
            "boron": soil_test.get("boron", 0),  # ppm
            "iron": soil_test.get("iron", 0),  # ppm
            "manganese": soil_test.get("manganese", 0)  # ppm
        }
        
        # Interpret nutrient levels
        status = {}
        for nutrient, value in nutrients.items():
            status[nutrient] = {
                "value": value,
                "level": self._interpret_nutrient_level(nutrient, value),
                "sufficiency": self._check_sufficiency(nutrient, value)
            }
        
        # Soil chemistry
        status["soil_chemistry"] = {
            "ph": {
                "value": soil_test.get("ph", 7.0),
                "status": self._interpret_ph(soil_test.get("ph", 7.0))
            },
            "organic_matter": {
                "value": soil_test.get("organic_matter", 2.0),
                "status": self._interpret_om(soil_test.get("organic_matter", 2.0))
            },
            "cec": {
                "value": soil_test.get("cec", 15),
                "status": self._interpret_cec(soil_test.get("cec", 15))
            }
        }
        
        return status
    
    async def _get_crop_nutrient_requirements(self, crop_type: str, target_yield: float) -> Dict[str, Any]:
        """Get crop-specific nutrient requirements"""
        
        # Standard nutrient requirements per ton of yield
        nutrient_req_per_ton = {
            "rice": {"N": 20, "P2O5": 10, "K2O": 25, "S": 3, "Zn": 0.5},
            "wheat": {"N": 25, "P2O5": 12, "K2O": 15, "S": 4, "Zn": 0.3},
            "cotton": {"N": 35, "P2O5": 15, "K2O": 30, "S": 5, "B": 0.1},
            "maize": {"N": 22, "P2O5": 8, "K2O": 18, "S": 3, "Zn": 0.4},
            "sugarcane": {"N": 2.5, "P2O5": 1.2, "K2O": 3.0, "S": 0.4},  # per ton
            "soybean": {"N": 80, "P2O5": 18, "K2O": 25, "S": 8}  # total for crop
        }
        
        base_req = nutrient_req_per_ton.get(crop_type, nutrient_req_per_ton["wheat"])
        
        # Calculate total requirements
        requirements = {}
        for nutrient, req_per_ton in base_req.items():
            if crop_type == "soybean":  # Fixed requirement crops
                requirements[nutrient] = req_per_ton
            else:
                requirements[nutrient] = req_per_ton * target_yield
        
        return {
            "crop_type": crop_type,
            "target_yield_tons": target_yield,
            "nutrient_requirements_kg_ha": requirements,
            "critical_stages": self._get_critical_nutrient_stages(crop_type)
        }
    
    async def _calculate_nutrient_balance(self, nutrient_status: Dict, 
                                        crop_requirements: Dict, previous_fertilizer: Dict) -> Dict[str, Any]:
        """Calculate nutrient surplus/deficit"""
        
        requirements = crop_requirements["nutrient_requirements_kg_ha"]
        balance = {}
        
        for nutrient in ["N", "P2O5", "K2O", "S"]:
            # Available from soil
            soil_available = nutrient_status.get(nutrient.lower(), {}).get("value", 0)
            
            # Required by crop
            crop_need = requirements.get(nutrient, 0)
            
            # Already applied
            previous_applied = previous_fertilizer.get(nutrient, 0)
            
            # Calculate deficit/surplus
            net_requirement = max(0, crop_need - soil_available - previous_applied)
            
            balance[nutrient] = {
                "soil_available": soil_available,
                "crop_requirement": crop_need,
                "previous_application": previous_applied,
                "net_requirement": net_requirement,
                "status": "deficit" if net_requirement > 0 else "sufficient"
            }
        
        return balance
    
    async def _generate_fertilizer_recommendations(self, nutrient_balance: Dict, 
                                                 field_size_ha: float, soil_type: str, crop_type: str) -> Dict[str, Any]:
        """Generate specific fertilizer recommendations"""
        
        recommendations = {
            "synthetic_fertilizers": [],
            "complex_fertilizers": [],
            "application_schedule": [],
            "total_cost_estimate": 0
        }
        
        # Primary nutrients
        n_need = nutrient_balance.get("N", {}).get("net_requirement", 0)
        p_need = nutrient_balance.get("P2O5", {}).get("net_requirement", 0) 
        k_need = nutrient_balance.get("K2O", {}).get("net_requirement", 0)
        
        if n_need > 0:
            recommendations["synthetic_fertilizers"].append({
                "fertilizer": "Urea",
                "nutrient_content": "46% N",
                "quantity_kg_ha": round(n_need / 0.46, 1),
                "total_quantity_kg": round((n_need / 0.46) * field_size_ha, 1),
                "application_method": "Split application - 50% at planting, 50% at tillering",
                "cost_per_kg": 8,  # INR
                "total_cost": round(((n_need / 0.46) * field_size_ha) * 8, 2)
            })
        
        if p_need > 0:
            recommendations["synthetic_fertilizers"].append({
                "fertilizer": "Single Super Phosphate (SSP)",
                "nutrient_content": "16% P2O5",
                "quantity_kg_ha": round(p_need / 0.16, 1),
                "total_quantity_kg": round((p_need / 0.16) * field_size_ha, 1),
                "application_method": "Full dose at planting as basal application",
                "cost_per_kg": 12,
                "total_cost": round(((p_need / 0.16) * field_size_ha) * 12, 2)
            })
        
        if k_need > 0:
            recommendations["synthetic_fertilizers"].append({
                "fertilizer": "Muriate of Potash (MOP)",
                "nutrient_content": "60% K2O",
                "quantity_kg_ha": round(k_need / 0.60, 1),
                "total_quantity_kg": round((k_need / 0.60) * field_size_ha, 1),
                "application_method": "Split application - 50% at planting, 50% at flowering",
                "cost_per_kg": 18,
                "total_cost": round(((k_need / 0.60) * field_size_ha) * 18, 2)
            })
        
        # Complex fertilizer option
        if n_need > 0 and p_need > 0 and k_need > 0:
            recommendations["complex_fertilizers"].append({
                "fertilizer": "NPK 20:20:20",
                "recommended_kg_ha": round(max(n_need/0.20, p_need/0.20, k_need/0.20), 1),
                "additional_requirements": "May need additional single nutrients",
                "cost_per_kg": 25,
                "advantages": ["Balanced nutrition", "Fewer applications", "Uniform distribution"]
            })
        
        # Calculate total cost
        total_cost = sum(fert["total_cost"] for fert in recommendations["synthetic_fertilizers"])
        recommendations["total_cost_estimate"] = total_cost
        
        return recommendations
    
    async def _get_organic_alternatives(self, nutrient_balance: Dict, field_size_ha: float) -> List[Dict]:
        """Provide organic fertilizer alternatives"""
        
        organic_options = []
        
        n_need = nutrient_balance.get("N", {}).get("net_requirement", 0)
        p_need = nutrient_balance.get("P2O5", {}).get("net_requirement", 0)
        k_need = nutrient_balance.get("K2O", {}).get("net_requirement", 0)
        
        if n_need > 0:
            organic_options.extend([
                {
                    "source": "Farm Yard Manure (FYM)",
                    "nutrient_content": "0.5% N, 0.2% P2O5, 0.5% K2O",
                    "quantity_needed_tons_ha": round(n_need / 5, 1),  # 0.5% N content
                    "benefits": ["Improves soil structure", "Slow nutrient release", "Increases organic matter"],
                    "cost_per_ton": 2000,  # INR
                    "application_timing": "15-20 days before planting"
                },
                {
                    "source": "Vermicompost",
                    "nutrient_content": "1.5% N, 1.0% P2O5, 1.5% K2O",
                    "quantity_needed_tons_ha": round(n_need / 15, 1),
                    "benefits": ["High quality organic matter", "Beneficial microorganisms", "Improved water retention"],
                    "cost_per_ton": 8000,
                    "application_timing": "At planting or as top dressing"
                }
            ])
        
        if p_need > 0:
            organic_options.append({
                "source": "Bone Meal",
                "nutrient_content": "3-4% N, 20% P2O5",
                "quantity_needed_kg_ha": round(p_need / 0.20, 1),
                "benefits": ["Slow release phosphorus", "Organic matter addition"],
                "cost_per_kg": 40,
                "application_timing": "Before planting, mixed with soil"
            })
        
        # Bio-fertilizers
        organic_options.extend([
            {
                "source": "Rhizobium (for legumes)",
                "nutrient_benefit": "Nitrogen fixation - 20-40 kg N/ha",
                "quantity_needed": "200g per 10kg seeds",
                "cost": 100,  # INR per packet
                "application": "Seed treatment before sowing"
            },
            {
                "source": "Phosphate Solubilizing Bacteria (PSB)",
                "nutrient_benefit": "Improves P availability",
                "quantity_needed": "500g/ha",
                "cost": 150,
                "application": "Soil application or seed treatment"
            }
        ])
        
        return organic_options
    
    def _get_application_timing(self, crop_type: str, nutrient_balance: Dict) -> Dict[str, List[str]]:
        """Get optimal fertilizer application timing"""
        
        timing_schedules = {
            "rice": {
                "basal": ["Full P2O5", "Full K2O", "25% N"],
                "tillering": ["50% N"],
                "panicle_initiation": ["25% N"]
            },
            "wheat": {
                "sowing": ["Full P2O5", "50% K2O", "33% N"],
                "crown_root_initiation": ["33% N"],
                "jointing": ["34% N", "50% K2O"]
            },
            "cotton": {
                "planting": ["Full P2O5", "25% K2O", "25% N"],
                "squaring": ["50% N", "25% K2O"],
                "flowering": ["25% N", "50% K2O"]
            }
        }
        
        return timing_schedules.get(crop_type, timing_schedules["wheat"])
    
    def _interpret_nutrient_level(self, nutrient: str, value: float) -> str:
        """Interpret nutrient levels as low/medium/high"""
        
        # Standard thresholds (would be region-specific in production)
        thresholds = {
            "nitrogen": {"low": 280, "high": 420},
            "phosphorus": {"low": 22, "high": 56},
            "potassium": {"low": 108, "high": 280},
            "sulfur": {"low": 10, "high": 20},
            "zinc": {"low": 0.6, "high": 1.2},
            "boron": {"low": 0.5, "high": 1.0}
        }
        
        thresh = thresholds.get(nutrient, {"low": 10, "high": 30})
        
        if value < thresh["low"]:
            return "low"
        elif value > thresh["high"]:
            return "high"
        else:
            return "medium"
    
    def _check_sufficiency(self, nutrient: str, value: float) -> str:
        """Check if nutrient level is sufficient"""
        level = self._interpret_nutrient_level(nutrient, value)
        return "sufficient" if level in ["medium", "high"] else "deficient"
    
    def _interpret_ph(self, ph: float) -> str:
        """Interpret soil pH"""
        if ph < 5.5:
            return "strongly_acidic"
        elif ph < 6.5:
            return "moderately_acidic"
        elif ph < 7.5:
            return "neutral"
        elif ph < 8.5:
            return "moderately_alkaline"
        else:
            return "strongly_alkaline"
    
    def _interpret_om(self, om: float) -> str:
        """Interpret organic matter content"""
        if om < 0.5:
            return "very_low"
        elif om < 1.0:
            return "low"
        elif om < 2.0:
            return "medium"
        else:
            return "high"
    
    def _interpret_cec(self, cec: float) -> str:
        """Interpret cation exchange capacity"""
        if cec < 5:
            return "very_low"
        elif cec < 15:
            return "low"
        elif cec < 25:
            return "medium"
        else:
            return "high"
    
    def _interpret_salinity(self, ec: float) -> str:
        """Interpret electrical conductivity (salinity)"""
        if ec < 2:
            return "non_saline"
        elif ec < 4:
            return "slightly_saline"
        elif ec < 8:
            return "moderately_saline"
        else:
            return "highly_saline"
    
    def _get_critical_nutrient_stages(self, crop_type: str) -> Dict[str, List[str]]:
        """Get critical nutrient uptake stages"""
        
        critical_stages = {
            "rice": {
                "nitrogen": ["tillering", "panicle_initiation", "grain_filling"],
                "phosphorus": ["early_growth", "flowering"],
                "potassium": ["tillering", "grain_filling"]
            },
            "wheat": {
                "nitrogen": ["tillering", "jointing", "grain_filling"],
                "phosphorus": ["early_growth", "flowering"],
                "potassium": ["tillering", "grain_filling"]
            }
        }
        
        return critical_stages.get(crop_type, critical_stages["wheat"])
    
    def _calculate_fertilizer_costs(self, recommendations: Dict, field_size_ha: float) -> Dict[str, float]:
        """Calculate total fertilizer costs"""
        
        total_cost = 0
        cost_breakdown = {}
        
        for fert in recommendations.get("synthetic_fertilizers", []):
            cost = fert.get("total_cost", 0)
            total_cost += cost
            cost_breakdown[fert["fertilizer"]] = cost
        
        return {
            "total_cost_inr": total_cost,
            "cost_per_hectare": round(total_cost / field_size_ha, 2) if field_size_ha > 0 else 0,
            "cost_breakdown": cost_breakdown
        }
    
    def _assess_environmental_impact(self, recommendations: Dict, soil_type: str) -> Dict[str, Any]:
        """Assess environmental impact of fertilizer recommendations"""
        
        total_n = sum(
            fert.get("total_quantity_kg", 0) * 0.46 
            for fert in recommendations.get("synthetic_fertilizers", []) 
            if "Urea" in fert.get("fertilizer", "")
        )
        
        return {
            "nitrogen_application_kg": total_n,
            "leaching_risk": "high" if total_n > 150 else "moderate" if total_n > 100 else "low",
            "recommendations": [
                "Split nitrogen applications to reduce leaching",
                "Use slow-release fertilizers if available",
                "Incorporate organic matter to improve nutrient retention",
                "Consider cover crops to capture residual nutrients"
            ]
        }
    
    def _create_monitoring_schedule(self, crop_type: str) -> List[Dict]:
        """Create nutrient monitoring schedule"""
        
        schedules = {
            "rice": [
                {"stage": "15 days after planting", "parameters": ["N status", "pH", "early deficiencies"]},
                {"stage": "Tillering", "parameters": ["N, P, K status", "micronutrient deficiencies"]},
                {"stage": "Flowering", "parameters": ["K status", "grain filling nutrients"]},
                {"stage": "Pre-harvest", "parameters": ["Soil residual nutrients", "next season planning"]}
            ],
            "wheat": [
                {"stage": "Crown root initiation", "parameters": ["N status", "establishment nutrients"]},
                {"stage": "Tillering", "parameters": ["N, P, K status", "winter hardiness"]},
                {"stage": "Jointing", "parameters": ["N status", "stem strength nutrients"]},
                {"stage": "Grain filling", "parameters": ["K status", "quality parameters"]}
            ]
        }
        
        return schedules.get(crop_type, schedules["wheat"])
    
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["nutrient_status", "fertilizer_recommendations", "application_timing"]
        return all(field in data for field in required_fields) and \
               isinstance(data["fertilizer_recommendations"], dict) and \
               isinstance(data["nutrient_status"], dict)
