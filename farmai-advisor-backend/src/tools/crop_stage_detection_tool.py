# src/tools/crop_stage_detection_tool.py
import os
from src.core.base_tool import BaseTool
from typing import Dict, Any, List
from datetime import datetime, timedelta

class CropStageDetectionTool(BaseTool):
    def __init__(self):
        super().__init__("CropStageDetectionTool")
        self.required_params = ["crop_type", "planting_date", "field_images"]
        self.optional_params = ["variety", "growing_conditions", "coordinates"]
        self.api_key = os.getenv("FARMONAUT_API_KEY")
        
    async def _fetch_real_data(self, crop_type: str, planting_date: str, 
                             field_images: List[str], **kwargs) -> Dict[str, Any]:
        """
        Analyze satellite imagery and field photos to determine crop growth stage
        """
        if not self.api_key:
            raise Exception("FARMONAUT_API_KEY not configured for satellite crop monitoring")
        
        variety = kwargs.get("variety", "common")
        coordinates = kwargs.get("coordinates", {})
        
        try:
            # Primary: Farmonaut Satellite Analysis
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            url = f"https://api.farmonaut.com/v1/crop-stage-analysis"
            payload = {
                "crop_type": crop_type,
                "planting_date": planting_date,
                "field_coordinates": coordinates,
                "variety": variety,
                "field_images": field_images  # URLs or base64 encoded images
            }
            
            response = await self._make_api_request(
                url=url,
                method="POST",
                headers=headers,
                json_data=payload
            )
            
            # Calculate days after planting
            planting_dt = datetime.strptime(planting_date, "%Y-%m-%d")
            days_after_planting = (datetime.now() - planting_dt).days
            
            return {
                "current_stage": response.get("growth_stage", "unknown"),
                "stage_confidence": response.get("confidence", 0.0),
                "days_after_planting": days_after_planting,
                "days_to_next_stage": response.get("days_to_next_stage", 0),
                "expected_harvest_date": response.get("harvest_date"),
                "growth_progress_percent": response.get("progress_percent", 0),
                "health_indicators": {
                    "canopy_coverage": response.get("canopy_coverage", 0),
                    "plant_height_cm": response.get("plant_height", 0),
                    "leaf_color_index": response.get("leaf_color", 0),
                    "stress_indicators": response.get("stress_signs", [])
                },
                "stage_specific_advice": self._get_stage_specific_advice(
                    response.get("growth_stage"), crop_type
                ),
                "upcoming_activities": self._get_upcoming_activities(
                    response.get("growth_stage"), crop_type, days_after_planting
                ),
                "satellite_analysis": {
                    "ndvi_value": response.get("ndvi", 0),
                    "vegetation_density": response.get("vegetation_density"),
                    "growth_uniformity": response.get("uniformity", "uniform"),
                    "analysis_date": response.get("analysis_date")
                },
                "phenology_calendar": self._get_phenology_calendar(crop_type, planting_date),
                "data_source": "farmonaut_satellite"
            }
            
        except Exception as e:
            # Secondary: EOS Crop Monitoring
            try:
                eos_key = os.getenv("EOS_API_KEY")
                if eos_key:
                    eos_url = "https://api.eos.com/v1/crop-monitoring"
                    response = await self._make_api_request(
                        url=eos_url,
                        headers={"Authorization": f"Bearer {eos_key}"},
                        json_data={
                            "crop": crop_type,
                            "planting_date": planting_date,
                            "coordinates": coordinates
                        }
                    )
                    
                    return {
                        "current_stage": response.get("stage"),
                        "data_source": "eos_crop_monitoring"
                    }
                    
            except Exception as e2:
                # Tertiary: Calculate based on growing degree days
                try:
                    # Get weather data for GDD calculation
                    weather_api_key = os.getenv("OPENWEATHER_API_KEY")
                    if weather_api_key and coordinates:
                        stage_info = await self._calculate_stage_from_gdd(
                            crop_type, planting_date, coordinates
                        )
                        
                        return {
                            "current_stage": stage_info["stage"],
                            "days_after_planting": stage_info["days"],
                            "growth_progress_percent": stage_info["progress"],
                            "data_source": "gdd_calculation",
                            "note": "Stage estimated from growing degree days"
                        }
                        
                except Exception as e3:
                    raise Exception(f"All crop stage detection methods failed. Satellite: {str(e)}, EOS: {str(e2)}, GDD: {str(e3)}")
    
    def _get_stage_specific_advice(self, stage: str, crop_type: str) -> List[str]:
        """Get advice specific to current growth stage"""
        advice_map = {
            "germination": [
                "Ensure adequate soil moisture for seed germination",
                "Monitor for pest attacks on emerging seedlings",
                "Avoid overwatering which can cause damping-off"
            ],
            "vegetative": [
                "Apply nitrogen fertilizer for leaf development",
                "Implement weed control measures",
                "Monitor for nutrient deficiency symptoms",
                "Ensure adequate irrigation for rapid growth"
            ],
            "flowering": [
                "Reduce irrigation frequency but maintain soil moisture",
                "Apply phosphorus and potassium fertilizers",
                "Monitor for flower drop due to stress",
                "Implement IPM for flower-attacking pests"
            ],
            "fruit_development": [
                "Maintain consistent soil moisture",
                "Support heavy branches if needed",
                "Monitor for fruit-specific diseases",
                "Apply foliar nutrients if required"
            ],
            "maturity": [
                "Reduce irrigation gradually",
                "Monitor for harvest readiness indicators",
                "Prepare harvesting equipment",
                "Plan post-harvest handling and storage"
            ]
        }
        
        return advice_map.get(stage, ["Monitor crop regularly and consult agricultural expert"])
    
    def _get_upcoming_activities(self, stage: str, crop_type: str, days_planted: int) -> List[Dict]:
        """Get upcoming farm activities based on growth stage"""
        activities = []
        
        stage_activities = {
            "germination": [
                {"activity": "First weeding", "days_from_now": 15},
                {"activity": "First fertilizer application", "days_from_now": 20}
            ],
            "vegetative": [
                {"activity": "Second fertilizer application", "days_from_now": 30},
                {"activity": "Pest monitoring", "days_from_now": 7}
            ],
            "flowering": [
                {"activity": "Flowering stage fertilizer", "days_from_now": 10},
                {"activity": "Pollination support", "days_from_now": 5}
            ],
            "fruit_development": [
                {"activity": "Fruit thinning if needed", "days_from_now": 14},
                {"activity": "Disease monitoring", "days_from_now": 7}
            ],
            "maturity": [
                {"activity": "Harvest preparation", "days_from_now": 10},
                {"activity": "Market planning", "days_from_now": 5}
            ]
        }
        
        return stage_activities.get(stage, [])
    
    def _get_phenology_calendar(self, crop_type: str, planting_date: str) -> Dict[str, str]:
        """Generate expected phenology calendar"""
        planting_dt = datetime.strptime(planting_date, "%Y-%m-%d")
        
        # Typical stage durations (days) - would be crop and variety specific
        stage_durations = {
            "rice": {
                "germination": 10, "tillering": 25, "stem_elongation": 35,
                "heading": 25, "grain_filling": 30, "maturity": 15
            },
            "wheat": {
                "germination": 7, "tillering": 30, "stem_elongation": 30,
                "heading": 20, "grain_filling": 25, "maturity": 10
            },
            "cotton": {
                "germination": 7, "squaring": 35, "flowering": 45,
                "boll_development": 50, "maturity": 30
            }
        }
        
        durations = stage_durations.get(crop_type, stage_durations["wheat"])
        
        calendar = {}
        current_date = planting_dt
        
        for stage, days in durations.items():
            current_date += timedelta(days=days)
            calendar[stage] = current_date.strftime("%Y-%m-%d")
            
        return calendar
    
    async def _calculate_stage_from_gdd(self, crop_type: str, planting_date: str, 
                                       coordinates: Dict) -> Dict[str, Any]:
        """Calculate growth stage from Growing Degree Days"""
        # This would integrate with weather API to get historical temperature data
        # and calculate accumulated GDD
        
        planting_dt = datetime.strptime(planting_date, "%Y-%m-%d")
        days_planted = (datetime.now() - planting_dt).days
        
        # Simplified GDD calculation (would use actual weather data)
        base_temp = 10  # Base temperature for most crops
        avg_daily_temp = 25  # Would get from weather API
        
        accumulated_gdd = max(0, avg_daily_temp - base_temp) * days_planted
        
        # Stage thresholds (GDD) - crop specific
        gdd_thresholds = {
            "germination": 50,
            "vegetative": 300,
            "flowering": 800,
            "fruit_development": 1200,
            "maturity": 1600
        }
        
        current_stage = "germination"
        for stage, threshold in gdd_thresholds.items():
            if accumulated_gdd >= threshold:
                current_stage = stage
                
        progress = min(100, (accumulated_gdd / max(gdd_thresholds.values())) * 100)
        
        return {
            "stage": current_stage,
            "days": days_planted,
            "progress": progress,
            "accumulated_gdd": accumulated_gdd
        }
    
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["current_stage", "days_after_planting", "health_indicators"]
        return all(field in data for field in required_fields) and \
               isinstance(data["days_after_planting"], int) and \
               data["days_after_planting"] >= 0
