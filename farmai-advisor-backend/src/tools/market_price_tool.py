# src/tools/market_price_tool.py
import os
from src.core.base_tool import BaseTool
from typing import Dict, Any

class MarketPriceTool(BaseTool):
    def __init__(self):
        super().__init__("MarketPriceTool")
        self.required_params = ["commodity", "market_location"]
        self.optional_params = ["quality_grade", "quantity", "date_range"]
        self.api_key = os.getenv("INDIA_GOV_API_KEY")
        
    async def _fetch_real_data(self, commodity: str, market_location: str, **kwargs) -> Dict[str, Any]:
        """
        Fetch current market prices from AgMarkNet and eNAM
        API Documentation: https://api.data.gov.in/
        """
        if not self.api_key:
            raise Exception("INDIA_GOV_API_KEY not configured. Get key from https://api.data.gov.in/")
        
        try:
            # Primary: AgMarkNet (Government agriculture market data)
            agmarknet_url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
            params = {
                "api-key": self.api_key,
                "format": "json",
                "filters[commodity]": commodity,
                "filters[market]": market_location,
                "filters[grade]": kwargs.get("quality_grade", ""),
                "limit": 10
            }
            
            response = await self._make_api_request(
                url=agmarknet_url,
                params=params
            )
            
            if response.get("records"):
                latest_record = response["records"][0]
                
                return {
                    "current_price": float(latest_record.get("modal_price", 0)),
                    "minimum_price": float(latest_record.get("min_price", 0)),
                    "maximum_price": float(latest_record.get("max_price", 0)),
                    "price_trend": self._calculate_price_trend(response["records"]),
                    "market_details": {
                        "market_name": latest_record.get("market"),
                        "state": latest_record.get("state"),
                        "district": latest_record.get("district"),
                        "commodity": latest_record.get("commodity"),
                        "variety": latest_record.get("variety"),
                        "grade": latest_record.get("grade")
                    },
                    "date": latest_record.get("arrival_date"),
                    "quantity_arrived": latest_record.get("quantity"),
                    "price_unit": "INR per quintal",
                    "data_source": "agmarknet_government"
                }
                
        except Exception as e:
            # Secondary: eNAM Platform API
            try:
                enam_url = "https://api.enam.gov.in/v1/market-prices"
                enam_key = os.getenv("ENAM_API_KEY")
                
                if enam_key:
                    response = await self._make_api_request(
                        url=enam_url,
                        params={
                            "commodity": commodity,
                            "market": market_location,
                            "api_key": enam_key
                        }
                    )
                    
                    return {
                        "current_price": response.get("price", 0),
                        "market_details": {
                            "market_name": response.get("market_name"),
                            "commodity": commodity
                        },
                        "data_source": "enam_platform"
                    }
                    
            except Exception as e2:
                # Tertiary: APIFarmer commodity prices
                try:
                    apifarmer_url = "https://apifarmer.com/v1/commodity-prices"
                    apifarmer_key = os.getenv("APIFARMER_API_KEY")
                    
                    if apifarmer_key:
                        response = await self._make_api_request(
                            url=apifarmer_url,
                            params={
                                "commodity": commodity,
                                "location": market_location,
                                "api_key": apifarmer_key
                            }
                        )
                        
                        return {
                            "current_price": response.get("price", 0),
                            "data_source": "apifarmer"
                        }
                        
                except Exception as e3:
                    raise Exception(f"All market APIs failed. AgMarkNet: {str(e)}, eNAM: {str(e2)}, APIFarmer: {str(e3)}")
    
    def _calculate_price_trend(self, records: list) -> str:
        """Calculate price trend from historical records"""
        if len(records) < 2:
            return "stable"
            
        current_price = float(records[0].get("modal_price", 0))
        previous_price = float(records[1].get("modal_price", 0))
        
        if current_price > previous_price * 1.05:  # 5% increase
            return "increasing"
        elif current_price < previous_price * 0.95:  # 5% decrease
            return "decreasing"
        else:
            return "stable"
        
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["current_price", "market_details", "date"]
        return all(field in data for field in required_fields) and \
               isinstance(data["current_price"], (int, float)) and \
               data["current_price"] >= 0
