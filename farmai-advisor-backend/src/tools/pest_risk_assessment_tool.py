# src/tools/pest_risk_assessment_tool.py
import os
from src.core.base_tool import BaseTool
from typing import Dict, Any, List
from datetime import datetime, timedelta

class PestRiskAssessmentTool(BaseTool):
    def __init__(self):
        super().__init__("PestRiskAssessmentTool")
        self.required_params = ["crop_type", "region", "current_weather"]
        self.optional_params = ["soil_conditions", "previous_outbreaks", "crop_stage", "field_history"]
        
    async def _fetch_real_data(self, crop_type: str, region: str, 
                             current_weather: Dict, **kwargs) -> Dict[str, Any]:
        """
        Query National IPM Database and local extension databases
        """
        soil_conditions = kwargs.get("soil_conditions", {})
        previous_outbreaks = kwargs.get("previous_outbreaks", [])
        crop_stage = kwargs.get("crop_stage", "vegetative")
        
        try:
            # Primary: National IPM Database
            ipm_url = "https://ipmdata.ipmcenters.org/api/v1/pests"
            params = {
                "crop": crop_type,
                "region": region,
                "temperature": current_weather.get("temperature", 25),
                "humidity": current_weather.get("humidity", 60),
                "season": self._get_current_season(),
                "crop_stage": crop_stage
            }
            
            response = await self._make_api_request(url=imp_url, params=params)
            
            # Calculate comprehensive risk assessment
            risk_assessment = await self._calculate_comprehensive_risk(
                response, current_weather, crop_type, region, previous_outbreaks
            )
            
            return {
                "overall_risk_level": risk_assessment["overall_risk"],
                "risk_score": risk_assessment["risk_score"],  # 0-100
                "probable_pests": [
                    {
                        "pest_name": pest.get("name"),
                        "scientific_name": pest.get("scientific_name"),
                        "risk_level": pest.get("risk_level"),
                        "probability": pest.get("probability"),
                        "potential_damage": pest.get("damage_potential"),
                        "life_stage": pest.get("active_stage"),
                        "peak_activity": pest.get("peak_season"),
                        "economic_threshold": pest.get("economic_threshold"),
                        "monitoring_method": pest.get("monitoring"),
                        "damage_symptoms": pest.get("damage_signs", [])
                    }
                    for pest in response.get("high_risk_pests", [])
                ],
                "environmental_risk_factors": {
                    "temperature_risk": self._assess_temperature_risk(current_weather.get("temperature", 25)),
                    "humidity_risk": self._assess_humidity_risk(current_weather.get("humidity", 60)),
                    "rainfall_risk": self._assess_rainfall_risk(current_weather.get("precipitation_mm", 0)),
                    "wind_risk": self._assess_wind_risk(current_weather.get("wind_speed", 5)),
                    "soil_moisture_risk": self._assess_soil_moisture_risk(soil_conditions.get("moisture", 50))
                },
                "seasonal_patterns": [
                    {
                        "pest": pattern.get("pest_name"),
                        "peak_months": pattern.get("peak_months", []),
                        "activity_pattern": pattern.get("pattern"),
                        "generation_cycle": pattern.get("cycle_days"),
                        "overwintering_stage": pattern.get("overwintering")
                    }
                    for pattern in response.get("seasonal_patterns", [])
                ],
                "prevention_measures": [
                    {
                        "measure": measure.get("practice"),
                        "timing": measure.get("timing"),
                        "effectiveness": measure.get("effectiveness"),
                        "cost_estimate": measure.get("cost", "low"),
                        "implementation": measure.get("how_to")
                    }
                    for measure in response.get("prevention", [])
                ],
                "monitoring_schedule": self._create_monitoring_schedule(
                    response.get("high_risk_pests", []), crop_stage
                ),
                "early_warning_indicators": [
                    {
                        "indicator": indicator.get("sign"),
                        "description": indicator.get("description"),
                        "action_threshold": indicator.get("threshold"),
                        "monitoring_frequency": indicator.get("frequency")
                    }
                    for indicator in response.get("warning_signs", [])
                ],
                "regional_outbreaks": self._get_regional_outbreak_data(region, crop_type),
                "integrated_management": {
                    "biological_control": response.get("biological_agents", []),
                    "cultural_practices": response.get("cultural_control", []),
                    "chemical_options": response.get("chemical_control", []),
                    "host_resistance": response.get("resistant_varieties", [])
                },
                "weather_forecast_impact": self._assess_weather_forecast_impact(
                    current_weather.get("forecast", [])
                ),
                "data_source": "ipm_national_database"
            }
            
        except Exception as e:
            # Secondary: Local Extension Database
            try:
                local_extension_url = f"https://api.{region.lower()}.extension.gov.in/pest-alerts"
                local_key = os.getenv(f"{region.upper()}_EXTENSION_API_KEY")
                
                if local_key:
                    response = await self._make_api_request(
                        url=local_extension_url,
                        params={
                            "crop": crop_type,
                            "season": self._get_current_season(),
                            "api_key": local_key
                        }
                    )
                    
                    return {
                        "overall_risk_level": response.get("risk_level", "moderate"),
                        "probable_pests": response.get("active_pests", []),
                        "prevention_measures": response.get("recommendations", []),
                        "data_source": "local_extension"
                    }
                    
            except Exception as e2:
                # Tertiary: Historical pattern analysis
                try:
                    historical_risk = await self._calculate_historical_risk(
                        crop_type, region, current_weather, previous_outbreaks
                    )
                    
                    return {
                        "overall_risk_level": historical_risk["risk_level"],
                        "probable_pests": historical_risk["likely_pests"],
                        "prevention_measures": historical_risk["recommendations"],
                        "data_source": "historical_analysis",
                        "note": "Risk assessment based on historical patterns"
                    }
                    
                except Exception as e3:
                    raise Exception(f"All pest risk assessment methods failed. IPM: {str(e)}, Extension: {str(e2)}, Historical: {str(e3)}")
    
    async def _calculate_comprehensive_risk(self, ipm_data: Dict, weather: Dict, 
                                          crop_type: str, region: str, 
                                          previous_outbreaks: List) -> Dict[str, Any]:
        """Calculate comprehensive pest risk score"""
        
        risk_factors = []
        
        # Weather-based risk (40% weightage)
        weather_risk = 0
        temp = weather.get("temperature", 25)
        humidity = weather.get("humidity", 60)
        
        # Temperature risk
        if 20 <= temp <= 30:  # Optimal for most pests
            weather_risk += 30
        elif 15 <= temp <= 35:  # Moderate risk range
            weather_risk += 20
        else:
            weather_risk += 10
            
        # Humidity risk
        if humidity > 80:  # High humidity favors many pests
            weather_risk += 30
        elif humidity > 60:
            weather_risk += 20
        else:
            weather_risk += 10
            
        risk_factors.append(("weather", weather_risk * 0.4))
        
        # Historical outbreak risk (30% weightage)
        outbreak_risk = 0
        if previous_outbreaks:
            recent_outbreaks = len([o for o in previous_outbreaks if o.get("year", 2020) >= 2023])
            outbreak_risk = min(40, recent_outbreaks * 10)  # Cap at 40
        risk_factors.append(("historical", outbreak_risk * 0.3))
        
        # Seasonal risk (20% weightage)
        seasonal_risk = self._calculate_seasonal_risk(crop_type, region)
        risk_factors.append(("seasonal", seasonal_risk * 0.2))
        
        # IPM database risk (10% weightage)
        ipm_risk = len(imp_data.get("high_risk_pests", [])) * 10
        risk_factors.append(("database", min(40, ipm_risk) * 0.1))
        
        # Calculate overall risk
        total_risk_score = sum(risk[1] for risk in risk_factors)
        
        if total_risk_score >= 70:
            overall_risk = "high"
        elif total_risk_score >= 40:
            overall_risk = "moderate"
        else:
            overall_risk = "low"
            
        return {
            "risk_score": round(total_risk_score, 1),
            "overall_risk": overall_risk,
            "risk_breakdown": dict(risk_factors)
        }
    
    def _assess_temperature_risk(self, temperature: float) -> Dict[str, Any]:
        """Assess pest risk based on temperature"""
        if 22 <= temperature <= 28:
            return {"level": "high", "reason": "Optimal temperature for pest development"}
        elif 18 <= temperature <= 32:
            return {"level": "moderate", "reason": "Favorable temperature for many pests"}
        else:
            return {"level": "low", "reason": "Sub-optimal temperature for pest activity"}
    
    def _assess_humidity_risk(self, humidity: float) -> Dict[str, Any]:
        """Assess pest risk based on humidity"""
        if humidity >= 80:
            return {"level": "high", "reason": "High humidity favors fungal diseases and many pests"}
        elif humidity >= 60:
            return {"level": "moderate", "reason": "Moderate humidity suitable for pest development"}
        else:
            return {"level": "low", "reason": "Low humidity unfavorable for most pests"}
    
    def _assess_rainfall_risk(self, rainfall: float) -> Dict[str, Any]:
        """Assess pest risk based on recent rainfall"""
        if rainfall > 50:
            return {"level": "high", "reason": "Heavy rainfall creates favorable conditions"}
        elif rainfall > 20:
            return {"level": "moderate", "reason": "Moderate rainfall may increase pest activity"}
        else:
            return {"level": "low", "reason": "Dry conditions generally reduce pest pressure"}
    
    def _assess_wind_risk(self, wind_speed: float) -> Dict[str, Any]:
        """Assess pest dispersal risk based on wind"""
        if 10 <= wind_speed <= 25:
            return {"level": "high", "reason": "Moderate winds aid pest dispersal"}
        elif wind_speed > 30:
            return {"level": "low", "reason": "Strong winds inhibit pest movement"}
        else:
            return {"level": "moderate", "reason": "Light winds allow localized pest movement"}
    
    def _assess_soil_moisture_risk(self, moisture: float) -> Dict[str, Any]:
        """Assess soil-dwelling pest risk based on moisture"""
        if 60 <= moisture <= 80:
            return {"level": "high", "reason": "Optimal soil moisture for soil pests"}
        elif moisture > 90:
            return {"level": "moderate", "reason": "Waterlogged conditions may reduce some soil pests"}
        else:
            return {"level": "low", "reason": "Dry soil unfavorable for most soil pests"}
    
    def _create_monitoring_schedule(self, high_risk_pests: List, crop_stage: str) -> List[Dict]:
        """Create pest monitoring schedule"""
        
        schedule = []
        
        for pest in high_risk_pests[:5]:  # Top 5 high-risk pests
            pest_name = pest.get("name", "Unknown pest")
            
            schedule.append({
                "pest": pest_name,
                "monitoring_frequency": "twice_weekly" if pest.get("risk_level") == "high" else "weekly",
                "monitoring_method": pest.get("monitoring_method", "visual_inspection"),
                "target_locations": pest.get("preferred_locations", ["leaves", "stems"]),
                "time_of_day": pest.get("active_time", "early_morning"),
                "action_threshold": pest.get("economic_threshold", "5% damage"),
                "record_keeping": ["pest_count", "damage_level", "distribution_pattern"]
            })
        
        # Add general monitoring
        schedule.append({
            "pest": "general_surveillance",
            "monitoring_frequency": "daily",
            "monitoring_method": "field_walk",
            "target_locations": ["entire_field", "field_borders"],
            "time_of_day": "early_morning",
            "record_keeping": ["weather_conditions", "crop_stage", "general_observations"]
        })
        
        return schedule
    
    def _get_regional_outbreak_data(self, region: str, crop_type: str) -> List[Dict]:
        """Get recent regional pest outbreak information"""
        
        # This would connect to pest surveillance databases
        # For now, returning structured placeholder data
        outbreak_data = [
            {
                "pest_name": "Brown Plant Hopper",
                "outbreak_location": f"Districts near {region}",
                "outbreak_date": "2024-08-15",
                "severity": "moderate",
                "affected_area_ha": 2500,
                "control_measures_taken": ["Chemical spray", "Resistant varieties"],
                "current_status": "under_control"
            },
            {
                "pest_name": "Fall Armyworm",
                "outbreak_location": f"{region} - Southern districts",
                "outbreak_date": "2024-07-20",
                "severity": "high",
                "affected_area_ha": 5000,
                "control_measures_taken": ["Pheromone traps", "Biocontrol agents"],
                "current_status": "declining"
            }
        ]
        
        # Filter by crop relevance
        relevant_outbreaks = []
        crop_pests = {
            "rice": ["Brown Plant Hopper", "Stem Borer", "Leaf Folder"],
            "wheat": ["Aphid", "Armyworm", "Rust"],
            "cotton": ["Bollworm", "Whitefly", "Aphid"],
            "maize": ["Fall Armyworm", "Stem Borer", "Aphid"]
        }
        
        relevant_pest_names = crop_pests.get(crop_type, [])
        for outbreak in outbreak_data:
            if any(pest in outbreak["pest_name"] for pest in relevant_pest_names):
                relevant_outbreaks.append(outbreak)
        
        return relevant_outbreaks
    
    def _assess_weather_forecast_impact(self, forecast: List[Dict]) -> Dict[str, Any]:
        """Assess how weather forecast affects pest risk"""
        
        if not forecast:
            return {"impact": "unknown", "recommendations": []}
        
        next_7_days = forecast[:7]
        
        # Analyze forecast patterns
        avg_temp = sum(day.get("temperature_max", 25) for day in next_7_days) / len(next_7_days)
        avg_humidity = sum(day.get("humidity", 60) for day in next_7_days) / len(next_7_days)
        total_rain = sum(day.get("precipitation_mm", 0) for day in next_7_days)
        
        impact_analysis = {
            "temperature_trend": "increasing" if next_7_days[-1].get("temperature_max", 25) > next_7_days[0].get("temperature_max", 25) else "stable",
            "humidity_trend": "increasing" if avg_humidity > 70 else "stable",
            "rainfall_expected": total_rain,
            "pest_risk_change": "increasing" if (avg_temp > 25 and avg_humidity > 75) else "stable"
        }
        
        recommendations = []
        if impact_analysis["pest_risk_change"] == "increasing":
            recommendations.extend([
                "Increase monitoring frequency to daily",
                "Prepare pest management materials",
                "Check economic thresholds more frequently"
            ])
        
        if total_rain > 30:
            recommendations.extend([
                "Monitor for fungal disease outbreaks",
                "Check drainage to prevent waterlogging",
                "Delay chemical applications until after rain"
            ])
        
        return {
            "impact": impact_analysis["pest_risk_change"],
            "analysis": impact_analysis,
            "recommendations": recommendations
        }
    
    def _calculate_seasonal_risk(self, crop_type: str, region: str) -> float:
        """Calculate seasonal pest risk based on current time"""
        
        current_month = datetime.now().month
        
        # Seasonal risk patterns (simplified)
        seasonal_patterns = {
            "rice": {
                "high_risk_months": [6, 7, 8, 9],  # Monsoon season
                "moderate_risk_months": [5, 10],
                "low_risk_months": [11, 12, 1, 2, 3, 4]
            },
            "wheat": {
                "high_risk_months": [12, 1, 2, 3],  # Winter crop season
                "moderate_risk_months": [11, 4],
                "low_risk_months": [5, 6, 7, 8, 9, 10]
            },
            "cotton": {
                "high_risk_months": [7, 8, 9, 10],  # Peak growing season
                "moderate_risk_months": [6, 11],
                "low_risk_months": [12, 1, 2, 3, 4, 5]
            }
        }
        
        pattern = seasonal_patterns.get(crop_type, seasonal_patterns["rice"])
        
        if current_month in pattern["high_risk_months"]:
            return 40  # High seasonal risk
        elif current_month in pattern["moderate_risk_months"]:
            return 25  # Moderate seasonal risk
        else:
            return 10  # Low seasonal risk
    
    async def _calculate_historical_risk(self, crop_type: str, region: str, 
                                       weather: Dict, outbreaks: List) -> Dict[str, Any]:
        """Calculate risk based on historical patterns"""
        
        # Analyze historical outbreak patterns
        recent_outbreaks = [o for o in outbreaks if o.get("year", 2020) >= 2022]
        
        # Common pests by crop and region
        common_pests = {
            "rice": ["Brown Plant Hopper", "Stem Borer", "Blast", "Bacterial Blight"],
            "wheat": ["Aphid", "Rust", "Armyworm", "Powdery Mildew"],
            "cotton": ["Bollworm", "Whitefly", "Aphid", "Fusarium Wilt"],
            "maize": ["Fall Armyworm", "Stem Borer", "Downy Mildew"]
        }
        
        likely_pests = []
        for pest in common_pests.get(crop_type, []):
            # Check if this pest had recent outbreaks
            recent_outbreak = any(pest in o.get("pest_name", "") for o in recent_outbreaks)
            
            likely_pests.append({
                "name": pest,
                "risk_level": "high" if recent_outbreak else "moderate",
                "probability": 0.8 if recent_outbreak else 0.4,
                "basis": "historical_outbreak" if recent_outbreak else "regional_common"
            })
        
        # Determine overall risk
        high_risk_pests = [p for p in likely_pests if p["risk_level"] == "high"]
        
        if len(high_risk_pests) >= 2:
            risk_level = "high"
        elif len(high_risk_pests) >= 1:
            risk_level = "moderate"
        else:
            risk_level = "low"
        
        return {
            "risk_level": risk_level,
            "likely_pests": likely_pests,
            "recommendations": [
                "Monitor for common regional pests",
                "Implement preventive cultural practices",
                "Keep pest management materials ready"
            ]
        }
    
    def _get_current_season(self) -> str:
        """Get current agricultural season"""
        month = datetime.now().month
        
        if month in [6, 7, 8, 9]:
            return "kharif"
        elif month in [10, 11, 12, 1, 2, 3]:
            return "rabi"
        else:
            return "summer"
    
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["overall_risk_level", "probable_pests", "prevention_measures"]
        return all(field in data for field in required_fields) and \
               isinstance(data["probable_pests"], list) and \
               data["overall_risk_level"] in ["low", "moderate", "high"]
