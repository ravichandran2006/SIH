# src/tools/pest_detection_tool.py
import os
import base64
from src.core.base_tool import BaseTool
from typing import Dict, Any

class PestDetectionTool(BaseTool):
    def __init__(self):
        super().__init__("PestDetectionTool")
        self.required_params = ["crop_type", "region", "image_path"]
        self.optional_params = ["weather_conditions", "season", "growth_stage"]
        self.api_key = os.getenv("AGRIO_API_KEY")
        self.api_base_url = "https://api.agrio.app/v1"
        
    async def _fetch_real_data(self, crop_type: str, region: str, image_path: str, **kwargs) -> Dict[str, Any]:
        """
        Integrate with Agrio AI-powered pest detection API
        API Documentation: https://agrio.app/developers/
        """
        if not self.api_key:
            raise Exception("AGRIO_API_KEY not configured. Get key from https://agrio.app/developers/")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            # Encode image to base64
            with open(image_path, 'rb') as image_file:
                image_base64 = base64.b64encode(image_file.read()).decode('utf-8')
            
            # Primary: Agrio Pest Detection API
            url = f"{self.api_base_url}/pest-detection"
            payload = {
                "image": image_base64,
                "crop_type": crop_type,
                "region": region,
                "weather_conditions": kwargs.get("weather_conditions", {}),
                "season": kwargs.get("season", "unknown"),
                "growth_stage": kwargs.get("growth_stage", "unknown"),
                "analysis_type": "pest_identification"
            }
            
            response = await self._make_api_request(
                url=url,
                method="POST",
                headers=headers,
                json_data=payload
            )
            
            return {
                "pest_identified": response.get("pest_name", "unknown"),
                "confidence_score": response.get("confidence", 0.0),
                "severity_level": response.get("severity", "unknown"),
                "affected_area_percentage": response.get("affected_area", 0),
                "treatment_recommendations": [
                    {
                        "treatment_type": rec.get("type"),
                        "product_name": rec.get("product"),
                        "application_rate": rec.get("rate"),
                        "timing": rec.get("timing"),
                        "safety_notes": rec.get("safety")
                    }
                    for rec in response.get("treatments", [])
                ],
                "prevention_measures": response.get("prevention", []),
                "monitoring_advice": response.get("monitoring", ""),
                "economic_threshold": response.get("economic_threshold", ""),
                "image_analysis": {
                    "image_quality": response.get("image_quality", "good"),
                    "analysis_timestamp": response.get("timestamp"),
                    "regions_analyzed": response.get("regions", [])
                },
                "data_source": "agrio_ai"
            }
            
        except Exception as e:
            # Secondary: Try IPM Database lookup
            try:
                ipm_url = "https://ipmdata.ipmcenters.org/api/v1/pests"
                params = {
                    "crop": crop_type,
                    "region": region,
                    "season": kwargs.get("season", "")
                }
                
                response = await self._make_api_request(
                    url=imp_url,
                    params=params
                )
                
                return {
                    "pest_identified": "database_lookup",
                    "confidence_score": 0.6,
                    "treatment_recommendations": response.get("treatments", []),
                    "data_source": "ipm_database"
                }
                
            except Exception as e2:
                # Tertiary: Local ML model (placeholder)
                raise Exception(f"Pest detection failed. Agrio: {str(e)}, IPM: {str(e2)}. Consider implementing local ML model.")
        
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["pest_identified", "confidence_score", "treatment_recommendations"]
        return all(field in data for field in required_fields) and \
               isinstance(data["confidence_score"], (int, float)) and \
               0 <= data["confidence_score"] <= 1
