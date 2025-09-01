# src/tools/disease_detection_tool.py
import os
import base64
from src.core.base_tool import BaseTool
from typing import Dict, Any, List

class DiseaseDetectionTool(BaseTool):
    def __init__(self):
        super().__init__("DiseaseDetectionTool")
        self.required_params = ["crop_type", "symptoms_image", "location"]
        self.optional_params = ["environmental_conditions", "crop_stage", "variety"]
        self.api_key = os.getenv("AGRIO_API_KEY")
        
    async def _fetch_real_data(self, crop_type: str, symptoms_image: str, 
                             location: str, **kwargs) -> Dict[str, Any]:
        """
        Integrate AI-powered plant disease detection services
        """
        if not self.api_key:
            raise Exception("AGRIO_API_KEY not configured. Get key from https://agrio.app/developers/")
        
        environmental_conditions = kwargs.get("environmental_conditions", {})
        crop_stage = kwargs.get("crop_stage", "unknown")
        variety = kwargs.get("variety", "common")
        
        try:
            # Primary: Agrio Disease Detection
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Encode image to base64
            with open(symptoms_image, 'rb') as image_file:
                image_base64 = base64.b64encode(image_file.read()).decode('utf-8')
            
            url = "https://api.agrio.app/v1/disease-detection"
            payload = {
                "image": image_base64,
                "crop_type": crop_type,
                "location": location,
                "environmental_conditions": environmental_conditions,
                "crop_stage": crop_stage,
                "variety": variety,
                "analysis_type": "disease_identification"
            }
            
            response = await self._make_api_request(
                url=url,
                method="POST",
                headers=headers,
                json_data=payload
            )
            
            return {
                "disease_identified": response.get("disease_name", "unknown"),
                "confidence_score": response.get("confidence", 0.0),
                "severity_level": response.get("severity", "unknown"),
                "affected_area_percentage": response.get("affected_area", 0),
                "disease_category": response.get("category", "unknown"),  # fungal, bacterial, viral, nutritional
                "pathogen_info": {
                    "scientific_name": response.get("pathogen_scientific_name", ""),
                    "common_names": response.get("common_names", []),
                    "pathogen_type": response.get("pathogen_type", ""),
                    "host_range": response.get("host_plants", [])
                },
                "symptoms_analysis": {
                    "primary_symptoms": response.get("primary_symptoms", []),
                    "secondary_symptoms": response.get("secondary_symptoms", []),
                    "distinctive_features": response.get("distinctive_features", []),
                    "progression_pattern": response.get("progression", "")
                },
                "treatment_options": [
                    {
                        "treatment_type": treatment.get("type"),  # chemical, biological, cultural
                        "active_ingredient": treatment.get("active_ingredient"),
                        "product_names": treatment.get("products", []),
                        "application_rate": treatment.get("rate"),
                        "application_method": treatment.get("method"),
                        "timing": treatment.get("timing"),
                        "number_of_applications": treatment.get("applications"),
                        "interval_days": treatment.get("interval"),
                        "preharvest_interval": treatment.get("phi"),
                        "resistance_risk": treatment.get("resistance_risk", "low")
                    }
                    for treatment in response.get("treatments", [])
                ],
                "prevention_measures": response.get("prevention", []),
                "cultural_practices": [
                    {
                        "practice": practice.get("method"),
                        "description": practice.get("description"),
                        "timing": practice.get("timing"),
                        "effectiveness": practice.get("effectiveness", "moderate")
                    }
                    for practice in response.get("cultural_control", [])
                ],
                "environmental_factors": {
                    "favorable_conditions": response.get("favorable_conditions", {}),
                    "temperature_range": response.get("temperature_range", ""),
                    "humidity_preference": response.get("humidity_preference", ""),
                    "seasonal_occurrence": response.get("seasonal_pattern", [])
                },
                "economic_impact": {
                    "yield_loss_potential": response.get("yield_loss", ""),
                    "economic_threshold": response.get("economic_threshold", ""),
                    "treatment_cost_estimate": response.get("treatment_cost", 0)
                },
                "monitoring_advice": response.get("monitoring", ""),
                "similar_diseases": [
                    {
                        "disease_name": similar.get("name"),
                        "distinguishing_features": similar.get("differences", [])
                    }
                    for similar in response.get("similar_diseases", [])
                ],
                "image_analysis": {
                    "image_quality": response.get("image_quality", "good"),
                    "analysis_regions": response.get("regions_analyzed", []),
                    "analysis_timestamp": response.get("timestamp"),
                    "additional_images_needed": response.get("need_more_images", False)
                },
                "data_source": "agrio_disease_detection"
            }
            
        except Exception as e:
            # Secondary: Plant Village API (if available)
            try:
                plantvillage_url = "https://api.plantvillage.org/v1/disease-detection"
                plantvillage_key = os.getenv("PLANTVILLAGE_API_KEY")
                
                if plantvillage_key:
                    response = await self._make_api_request(
                        url=plantvillage_url,
                        headers={"Authorization": f"Bearer {plantvillage_key}"},
                        json_data={
                            "image": image_base64,
                            "crop": crop_type,
                            "location": location
                        }
                    )
                    
                    return {
                        "disease_identified": response.get("disease"),
                        "confidence_score": response.get("confidence", 0.0),
                        "treatment_options": response.get("treatments", []),
                        "data_source": "plant_village"
                    }
                    
            except Exception as e2:
                # Tertiary: Rule-based disease identification
                try:
                    rule_based_diagnosis = await self._rule_based_diagnosis(
                        crop_type, location, environmental_conditions, crop_stage
                    )
                    
                    return {
                        "disease_identified": rule_based_diagnosis["likely_disease"],
                        "confidence_score": 0.6,  # Lower confidence for rule-based
                        "treatment_options": rule_based_diagnosis["treatments"],
                        "data_source": "rule_based_diagnosis",
                        "note": "Diagnosis based on location and environmental conditions. Recommend laboratory confirmation."
                    }
                    
                except Exception as e3:
                    raise Exception(f"All disease detection methods failed. Agrio: {str(e)}, PlantVillage: {str(e2)}, Rules: {str(e3)}")
    
    async def _rule_based_diagnosis(self, crop_type: str, location: str, 
                                  env_conditions: Dict, crop_stage: str) -> Dict[str, Any]:
        """Rule-based disease diagnosis based on location and conditions"""
        
        # Common diseases by crop and region (simplified)
        disease_patterns = {
            "rice": {
                "high_humidity": {
                    "disease": "Blast",
                    "treatments": ["Tricyclazole", "Carbendazim"],
                    "conditions": "High humidity, moderate temperature"
                },
                "flooding": {
                    "disease": "Bacterial Blight",
                    "treatments": ["Streptocycline", "Copper compounds"],
                    "conditions": "Waterlogged conditions"
                }
            },
            "wheat": {
                "cool_humid": {
                    "disease": "Yellow Rust",
                    "treatments": ["Propiconazole", "Tebuconazole"],
                    "conditions": "Cool, humid weather"
                },
                "warm_humid": {
                    "disease": "Brown Rust",
                    "treatments": ["Mancozeb", "Propiconazole"],
                    "conditions": "Warm, humid conditions"
                }
            },
            "cotton": {
                "high_temp": {
                    "disease": "Fusarium Wilt",
                    "treatments": ["Carbendazim", "Cultural practices"],
                    "conditions": "High temperature, water stress"
                }
            }
        }
        
        crop_diseases = disease_patterns.get(crop_type, disease_patterns["wheat"])
        
        # Simple condition matching
        humidity = env_conditions.get("humidity", 50)
        temperature = env_conditions.get("temperature", 25)
        
        if humidity > 80 and temperature < 25:
            condition_key = "cool_humid"
        elif humidity > 80 and temperature > 25:
            condition_key = "warm_humid"
        elif humidity > 90:
            condition_key = "high_humidity"
        elif temperature > 35:
            condition_key = "high_temp"
        else:
            condition_key = list(crop_diseases.keys())[0]  # Default to first
        
        disease_info = crop_diseases.get(condition_key, list(crop_diseases.values())[0])
        
        return {
            "likely_disease": disease_info["disease"],
            "treatments": disease_info["treatments"],
            "conditions": disease_info["conditions"]
        }
    
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["disease_identified", "severity_level", "treatment_options"]
        return all(field in data for field in required_fields) and \
               isinstance(data["treatment_options"], list) and \
               isinstance(data.get("confidence_score", 0), (int, float))
