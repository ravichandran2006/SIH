# src/tools/soil_moisture_tool.py
import os
from src.core.base_tool import BaseTool, ToolResponse, ToolStatus
from typing import Dict, Any

class SoilMoistureTool(BaseTool):
    def __init__(self):
        super().__init__("SoilMoistureTool")
        self.required_params = ["field_id", "depth_cm"]
        self.optional_params = ["sensor_type", "location_coords"]
        self.api_key = os.getenv("SENSOTERRA_API_KEY")
        self.api_base_url = "https://api.sensoterra.com/v1"
        
    async def _fetch_real_data(self, field_id: str, depth_cm: int, **kwargs) -> Dict[str, Any]:
        """
        Integrate with Sensoterra wireless soil moisture sensors
        API Documentation: https://sensoterra.com/api-docs/
        """
        if not self.api_key:
            raise Exception("SENSOTERRA_API_KEY not configured. Get key from https://sensoterra.com/")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Primary: Sensoterra API
        url = f"{self.api_base_url}/customer/moisture"
        payload = {
            "field_id": field_id,
            "depth": depth_cm,
            "sensor_type": kwargs.get("sensor_type", "wireless"),
            "timestamp_from": kwargs.get("timestamp_from"),
            "timestamp_to": kwargs.get("timestamp_to")
        }
        
        try:
            response = await self._make_api_request(
                url=url,
                method="POST",
                headers=headers,
                json_data=payload
            )
            
            # Process Sensoterra response format
            return {
                "moisture_percentage": response.get("moisture_percent", 0),
                "temperature_celsius": response.get("temperature", 0),
                "conductivity": response.get("conductivity", 0),
                "location": {
                    "field_id": field_id,
                    "coordinates": kwargs.get("location_coords", {})
                },
                "sensor_info": {
                    "sensor_id": response.get("sensor_id"),
                    "battery_level": response.get("battery_percent"),
                    "last_reading": response.get("timestamp")
                },
                "measurement_depth_cm": depth_cm,
                "data_source": "sensoterra_wireless"
            }
            
        except Exception as e:
            # Secondary: Try EOSDA Satellite soil moisture
            try:
                eosda_url = "https://api.eosda.com/v1/soil-moisture"
                eosda_response = await self._make_api_request(
                    url=eosda_url,
                    params={"field": field_id, "depth": depth_cm}
                )
                
                return {
                    "moisture_percentage": eosda_response.get("soil_moisture_percent", 0),
                    "temperature_celsius": eosda_response.get("soil_temperature", 0),
                    "location": {"field_id": field_id},
                    "measurement_depth_cm": depth_cm,
                    "data_source": "eosda_satellite"
                }
                
            except Exception as e2:
                raise Exception(f"Both Sensoterra and EOSDA failed. Sensoterra: {str(e)}, EOSDA: {str(e2)}")
        
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["moisture_percentage", "temperature_celsius", "location"]
        return all(field in data for field in required_fields) and \
               isinstance(data["moisture_percentage"], (int, float)) and \
               0 <= data["moisture_percentage"] <= 100
