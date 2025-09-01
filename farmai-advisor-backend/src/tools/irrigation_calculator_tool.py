# src/tools/irrigation_calculator_tool.py
import os
import math
from datetime import datetime, timedelta
from src.core.base_tool import BaseTool
from typing import Dict, Any

class IrrigationCalculatorTool(BaseTool):
    def __init__(self):
        super().__init__("IrrigationCalculatorTool")
        self.required_params = ["crop_type", "soil_moisture", "weather_forecast", "field_size_ha"]
        self.optional_params = ["soil_type", "irrigation_method", "crop_stage", "target_yield"]
        
    async def _fetch_real_data(self, crop_type: str, soil_moisture: float, 
                             weather_forecast: Dict, field_size_ha: float, **kwargs) -> Dict[str, Any]:
        """
        Calculate irrigation requirements based on:
        - Crop water requirements (Kc values)
        - Evapotranspiration rates
        - Soil field capacity
        - Weather predictions
        """
        
        soil_type = kwargs.get("soil_type", "loamy")
        irrigation_method = kwargs.get("irrigation_method", "drip")
        crop_stage = kwargs.get("crop_stage", "vegetative")
        target_yield = kwargs.get("target_yield", 0)
        
        try:
            # Step 1: Get crop coefficient (Kc) from crop database
            crop_coefficients = await self._get_crop_coefficients(crop_type, crop_stage)
            
            # Step 2: Calculate reference evapotranspiration (ET0) from weather
            et0 = await self._calculate_reference_et(weather_forecast)
            
            # Step 3: Calculate crop evapotranspiration (ETc = Kc × ET0)
            etc = crop_coefficients["kc"] * et0
            
            # Step 4: Determine soil water deficit
            soil_parameters = await self._get_soil_parameters(soil_type)
            water_deficit = await self._calculate_water_deficit(
                soil_moisture, soil_parameters, field_size_ha
            )
            
            # Step 5: Calculate irrigation volume needed
            irrigation_efficiency = self._get_irrigation_efficiency(irrigation_method)
            net_irrigation_need = max(0, etc - water_deficit["effective_rainfall"])
            gross_irrigation_need = net_irrigation_need / irrigation_efficiency
            
            # Step 6: Determine optimal irrigation schedule
            irrigation_schedule = await self._calculate_irrigation_schedule(
                gross_irrigation_need, soil_type, weather_forecast
            )
            
            return {
                "irrigation_amount_mm": round(gross_irrigation_need, 2),
                "irrigation_amount_liters": round(gross_irrigation_need * field_size_ha * 10000, 0),
                "irrigation_duration_hours": irrigation_schedule["duration_hours"],
                "next_irrigation_date": irrigation_schedule["next_date"],
                "frequency_days": irrigation_schedule["frequency"],
                "water_deficit_analysis": {
                    "current_soil_moisture": soil_moisture,
                    "field_capacity": soil_parameters["field_capacity"],
                    "wilting_point": soil_parameters["wilting_point"],
                    "available_water": soil_parameters["available_water"],
                    "depletion_level": water_deficit["depletion_percent"]
                },
                "crop_water_requirements": {
                    "crop_coefficient": crop_coefficients["kc"],
                    "crop_stage": crop_stage,
                    "reference_et_mm_day": round(et0, 2),
                    "crop_et_mm_day": round(etc, 2),
                    "water_stress_threshold": crop_coefficients["stress_threshold"]
                },
                "irrigation_efficiency": {
                    "method": irrigation_method,
                    "efficiency_percent": round(irrigation_efficiency * 100, 1),
                    "water_savings_potential": self._calculate_water_savings(irrigation_method)
                },
                "weather_considerations": {
                    "effective_rainfall_mm": water_deficit["effective_rainfall"],
                    "evapotranspiration_forecast": et0,
                    "wind_effect": weather_forecast.get("wind_speed", 0) > 15
                },
                "optimization_recommendations": [
                    "Apply irrigation during early morning (5-8 AM) to minimize evaporation",
                    f"Use {irrigation_method} irrigation for {round(irrigation_efficiency*100)}% efficiency",
                    "Monitor soil moisture at 30cm depth for accurate scheduling",
                    "Adjust frequency based on weather forecast and crop response"
                ],
                "cost_analysis": {
                    "water_cost_estimate": self._estimate_water_cost(gross_irrigation_need, field_size_ha),
                    "energy_cost_estimate": self._estimate_energy_cost(irrigation_schedule["duration_hours"]),
                    "potential_yield_impact": self._estimate_yield_impact(water_deficit["depletion_percent"])
                },
                "data_source": "calculated_irrigation_requirements"
            }
            
        except Exception as e:
            raise Exception(f"Irrigation calculation failed: {str(e)}")
    
    async def _get_crop_coefficients(self, crop_type: str, crop_stage: str) -> Dict[str, float]:
        """Get crop-specific water coefficients"""
        # This would connect to FAO crop database or agricultural university database
        crop_data = {
            "rice": {
                "initial": {"kc": 1.05, "stress_threshold": 0.8},
                "development": {"kc": 1.10, "stress_threshold": 0.8},
                "mid_season": {"kc": 1.20, "stress_threshold": 0.8},
                "late_season": {"kc": 0.90, "stress_threshold": 0.6}
            },
            "wheat": {
                "initial": {"kc": 0.40, "stress_threshold": 0.6},
                "development": {"kc": 0.70, "stress_threshold": 0.6},
                "mid_season": {"kc": 1.15, "stress_threshold": 0.5},
                "late_season": {"kc": 0.40, "stress_threshold": 0.4}
            },
            "cotton": {
                "initial": {"kc": 0.35, "stress_threshold": 0.7},
                "development": {"kc": 0.75, "stress_threshold": 0.7},
                "mid_season": {"kc": 1.15, "stress_threshold": 0.6},
                "late_season": {"kc": 0.70, "stress_threshold": 0.6}
            }
        }
        
        crop_info = crop_data.get(crop_type.lower(), crop_data["wheat"])  # Default to wheat
        stage_info = crop_info.get(crop_stage, crop_info["mid_season"])  # Default to mid-season
        
        return stage_info
    
    async def _calculate_reference_et(self, weather_forecast: Dict) -> float:
        """Calculate reference evapotranspiration using Penman-Monteith equation"""
        # Simplified ET0 calculation - in production, use full Penman-Monteith
        temp = weather_forecast.get("current_weather", {}).get("temperature", 25)
        humidity = weather_forecast.get("current_weather", {}).get("humidity", 60)
        wind_speed = weather_forecast.get("current_weather", {}).get("wind_speed", 2)
        
        # Simplified ET0 formula (mm/day)
        et0 = 0.0023 * (temp + 17.8) * math.sqrt(abs(temp - humidity)) * (wind_speed + 1)
        return max(1.0, min(et0, 12.0))  # Reasonable bounds
    
    async def _get_soil_parameters(self, soil_type: str) -> Dict[str, float]:
        """Get soil-specific water holding parameters"""
        soil_params = {
            "sandy": {
                "field_capacity": 10,  # % by volume
                "wilting_point": 4,
                "available_water": 6,
                "infiltration_rate": 30  # mm/hour
            },
            "loamy": {
                "field_capacity": 22,
                "wilting_point": 10,
                "available_water": 12,
                "infiltration_rate": 15
            },
            "clay": {
                "field_capacity": 35,
                "wilting_point": 18,
                "available_water": 17,
                "infiltration_rate": 5
            }
        }
        
        return soil_params.get(soil_type, soil_params["loamy"])
    
    async def _calculate_water_deficit(self, current_moisture: float, 
                                     soil_params: Dict, field_size_ha: float) -> Dict[str, float]:
        """Calculate current water deficit in soil"""
        field_capacity = soil_params["field_capacity"]
        wilting_point = soil_params["wilting_point"]
        
        # Calculate depletion percentage
        if current_moisture <= wilting_point:
            depletion_percent = 100
        elif current_moisture >= field_capacity:
            depletion_percent = 0
        else:
            available_range = field_capacity - wilting_point
            current_available = current_moisture - wilting_point
            depletion_percent = ((available_range - current_available) / available_range) * 100
        
        # Effective rainfall (simplified - would integrate with weather data)
        effective_rainfall = 0  # mm - would be calculated from weather forecast
        
        return {
            "depletion_percent": round(depletion_percent, 1),
            "effective_rainfall": effective_rainfall,
            "water_deficit_mm": max(0, field_capacity - current_moisture)
        }
    
    def _get_irrigation_efficiency(self, method: str) -> float:
        """Get irrigation method efficiency"""
        efficiencies = {
            "drip": 0.90,
            "sprinkler": 0.80,
            "furrow": 0.60,
            "flood": 0.45,
            "center_pivot": 0.85
        }
        return efficiencies.get(method, 0.75)
    
    async def _calculate_irrigation_schedule(self, irrigation_need_mm: float, 
                                           soil_type: str, weather_forecast: Dict) -> Dict[str, Any]:
        """Calculate optimal irrigation timing and duration"""
        soil_params = await self._get_soil_parameters(soil_type)
        infiltration_rate = soil_params["infiltration_rate"]
        
        # Duration based on infiltration rate
        duration_hours = min(8, max(1, irrigation_need_mm / infiltration_rate))
        
        # Frequency based on soil type and weather
        if soil_type == "sandy":
            base_frequency = 3  # days
        elif soil_type == "clay":
            base_frequency = 7
        else:
            base_frequency = 5
        
        # Adjust for weather
        rain_expected = any(
            day.get("precipitation_mm", 0) > 5 
            for day in weather_forecast.get("forecast", [])[:3]
        )
        
        if rain_expected:
            base_frequency += 2
        
        next_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        return {
            "duration_hours": round(duration_hours, 1),
            "frequency": base_frequency,
            "next_date": next_date
        }
    
    def _calculate_water_savings(self, method: str) -> str:
        """Calculate potential water savings compared to flood irrigation"""
        savings = {
            "drip": "40-60% water savings vs flood irrigation",
            "sprinkler": "20-30% water savings vs flood irrigation",
            "furrow": "10-20% water savings vs flood irrigation",
            "flood": "Baseline method",
            "center_pivot": "25-35% water savings vs flood irrigation"
        }
        return savings.get(method, "Unknown method")
    
    def _estimate_water_cost(self, irrigation_mm: float, field_size_ha: float) -> Dict[str, float]:
        """Estimate water cost"""
        total_liters = irrigation_mm * field_size_ha * 10000
        cost_per_1000_liters = 20  # INR - would be location specific
        
        return {
            "total_water_liters": total_liters,
            "estimated_cost_inr": round(total_liters * cost_per_1000_liters / 1000, 2)
        }
    
    def _estimate_energy_cost(self, duration_hours: float) -> Dict[str, float]:
        """Estimate energy cost for pumping"""
        power_kw = 5  # Typical pump power
        cost_per_kwh = 6  # INR
        
        return {
            "power_consumption_kwh": round(power_kw * duration_hours, 2),
            "estimated_cost_inr": round(power_kw * duration_hours * cost_per_kwh, 2)
        }
    
    def _estimate_yield_impact(self, depletion_percent: float) -> str:
        """Estimate yield impact of water stress"""
        if depletion_percent > 80:
            return "Critical water stress - potential 30-50% yield loss"
        elif depletion_percent > 60:
            return "Moderate water stress - potential 10-20% yield loss"
        elif depletion_percent > 40:
            return "Mild water stress - potential 5-10% yield loss"
        else:
            return "Adequate water - optimal yield potential"
    
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["irrigation_amount_mm", "irrigation_duration_hours", "next_irrigation_date"]
        return all(field in data for field in required_fields) and \
               isinstance(data["irrigation_amount_mm"], (int, float)) and \
               data["irrigation_amount_mm"] >= 0
