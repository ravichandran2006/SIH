# src/tools/weather_analysis_tool.py
import os
from src.core.base_tool import BaseTool
from typing import Dict, Any

class WeatherAnalysisTool(BaseTool):
    def __init__(self):
        super().__init__("WeatherAnalysisTool")
        self.required_params = ["latitude", "longitude"]
        self.optional_params = ["days_forecast", "historical_days", "include_agro_data"]
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        self.api_base_url = "https://api.openweathermap.org/data/2.5"
        
    async def _fetch_real_data(self, latitude: float, longitude: float, **kwargs) -> Dict[str, Any]:
        """
        Integrate with OpenWeather Agro API for agricultural weather data
        API Documentation: https://openweathermap.org/api/agro
        """
        if not self.api_key:
            raise Exception("OPENWEATHER_API_KEY not configured. Get key from https://openweathermap.org/api")
        
        days_forecast = kwargs.get("days_forecast", 7)
        include_agro = kwargs.get("include_agro_data", True)
        
        params = {
            "lat": latitude,
            "lon": longitude,
            "appid": self.api_key,
            "units": "metric"
        }
        
        try:
            # Primary: OpenWeather Agro API
            if include_agro:
                agro_url = f"{self.api_base_url}/agro/weather/forecast"
                params["days"] = days_forecast
                
                response = await self._make_api_request(
                    url=agro_url,
                    params=params
                )
                
                return {
                    "current_weather": {
                        "temperature": response["main"]["temp"],
                        "humidity": response["main"]["humidity"],
                        "pressure": response["main"]["pressure"],
                        "wind_speed": response["wind"]["speed"],
                        "wind_direction": response["wind"]["deg"],
                        "visibility": response.get("visibility", 0),
                        "uv_index": response.get("uvi", 0)
                    },
                    "forecast": [
                        {
                            "date": day["dt_txt"],
                            "temperature_max": day["main"]["temp_max"],
                            "temperature_min": day["main"]["temp_min"],
                            "humidity": day["main"]["humidity"],
                            "precipitation_mm": day.get("rain", {}).get("3h", 0),
                            "wind_speed": day["wind"]["speed"],
                            "conditions": day["weather"][0]["description"]
                        }
                        for day in response["list"][:days_forecast]
                    ],
                    "agricultural_indicators": {
                        "growing_degree_days": response.get("gdd", 0),
                        "evapotranspiration": response.get("et0", 0),
                        "soil_temperature": response.get("soil_temp", 0),
                        "dew_point": response.get("dew_point", 0)
                    },
                    "alerts": [
                        {
                            "type": alert.get("event"),
                            "description": alert.get("description"),
                            "severity": alert.get("severity"),
                            "start_time": alert.get("start"),
                            "end_time": alert.get("end")
                        }
                        for alert in response.get("alerts", [])
                    ],
                    "location": {
                        "latitude": latitude,
                        "longitude": longitude,
                        "timezone": response.get("timezone")
                    },
                    "data_source": "openweather_agro"
                }
            
        except Exception as e:
            # Secondary: Weatherbit Agriculture API
            try:
                weatherbit_url = "https://api.weatherbit.io/v2.0/forecast/agweather"
                weatherbit_key = os.getenv("WEATHERBIT_API_KEY")
                
                if weatherbit_key:
                    response = await self._make_api_request(
                        url=weatherbit_url,
                        params={
                            "lat": latitude,
                            "lon": longitude,
                            "key": weatherbit_key,
                            "days": days_forecast
                        }
                    )
                    
                    return {
                        "current_weather": {
                            "temperature": response["data"][0]["temp"],
                            "humidity": response["data"][0]["rh"],
                            "wind_speed": response["data"][0]["wind_spd"],
                            "precipitation_mm": response["data"][0]["precip"]
                        },
                        "data_source": "weatherbit_agriculture"
                    }
                    
            except Exception as e2:
                # Tertiary: Visual Crossing Agriculture API
                try:
                    vc_url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{latitude},{longitude}"
                    vc_key = os.getenv("VISUAL_CROSSING_API_KEY")
                    
                    if vc_key:
                        response = await self._make_api_request(
                            url=vc_url,
                            params={
                                "key": vc_key,
                                "elements": "temp,humidity,precip,windspeed,conditions",
                                "include": "days,alerts"
                            }
                        )
                        
                        return {
                            "current_weather": {
                                "temperature": response["currentConditions"]["temp"],
                                "humidity": response["currentConditions"]["humidity"],
                                "wind_speed": response["currentConditions"]["windspeed"]
                            },
                            "data_source": "visual_crossing"
                        }
                        
                except Exception as e3:
                    raise Exception(f"All weather APIs failed. OpenWeather: {str(e)}, Weatherbit: {str(e2)}, Visual Crossing: {str(e3)}")
        
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["current_weather", "location"]
        return all(field in data for field in required_fields) and \
               "temperature" in data["current_weather"] and \
               isinstance(data["current_weather"]["temperature"], (int, float))
