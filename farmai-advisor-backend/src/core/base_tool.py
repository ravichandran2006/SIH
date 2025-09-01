# src/core/base_tool.py
import asyncio
import aiohttp
import os
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ToolStatus(Enum):
    SUCCESS = "success"
    FALLBACK = "fallback"
    ERROR = "error"

@dataclass
class ToolResponse:
    data: Dict[str, Any]
    status: ToolStatus
    confidence: float  # 0.0 to 1.0
    source: str
    timestamp: datetime
    warnings: List[str]
    metadata: Dict[str, Any]

class BaseTool(ABC):
    """All tools must follow this interface - never use hardcoded data"""
    
    def __init__(self, tool_name: str):
        self.tool_name = tool_name
        self.required_params = []
        self.optional_params = []
        self.fallback_enabled = True
        self.timeout_seconds = 30
        self.retry_attempts = 3
        self.api_base_url = ""
        self.api_key = ""
        
    @abstractmethod
    async def _fetch_real_data(self, **kwargs) -> Dict[str, Any]:
        """MUST be implemented - actual API/database calls"""
        raise NotImplementedError(f"Each tool must implement _fetch_real_data(). Tool: {self.tool_name}")
        
    @abstractmethod  
    def _validate_response(self, data: Dict) -> bool:
        """Validate response data structure and content"""
        raise NotImplementedError(f"Each tool must implement _validate_response(). Tool: {self.tool_name}")
        
    def _get_fallback_data(self, **kwargs) -> ToolResponse:
        """Temporary fallback - clearly marked as simulated"""
        return ToolResponse(
            data={"error": "Real data source not connected", "tool": self.tool_name},
            status=ToolStatus.FALLBACK,
            confidence=0.1,  # Very low confidence
            source=f"{self.tool_name}_fallback",
            timestamp=datetime.now(),
            warnings=[f"CRITICAL: {self.tool_name} not connected to real data source"],
            metadata={
                "implementation_required": f"Implement _fetch_real_data() for {self.tool_name}",
                "real_api_needed": True,
                "fallback_reason": "No real data integration"
            }
        )
        
    async def execute(self, **kwargs) -> ToolResponse:
        """Main execution method with error handling and fallback"""
        # Validate required parameters
        missing_params = [p for p in self.required_params if p not in kwargs]
        if missing_params:
            return ToolResponse(
                data={"error": f"Missing required parameters: {missing_params}"},
                status=ToolStatus.ERROR,
                confidence=0.0,
                source=self.tool_name,
                timestamp=datetime.now(),
                warnings=[f"Missing parameters: {missing_params}"],
                metadata={"validation_failed": True}
            )
        
        # Attempt real data fetch with retries
        for attempt in range(self.retry_attempts):
            try:
                logger.info(f"🔧 {self.tool_name}: Attempting data fetch (attempt {attempt + 1})")
                data = await self._fetch_real_data(**kwargs)
                
                if self._validate_response(data):
                    return ToolResponse(
                        data=data,
                        status=ToolStatus.SUCCESS,
                        confidence=0.95,  # High confidence for real data
                        source=f"{self.tool_name}_primary",
                        timestamp=datetime.now(),
                        warnings=[],
                        metadata={"attempt": attempt + 1, "data_source": "primary"}
                    )
                else:
                    logger.warning(f"⚠️  Data validation failed for {self.tool_name}")
                    
            except Exception as e:
                logger.error(f"❌ {self.tool_name} attempt {attempt + 1} failed: {str(e)}")
                if attempt == self.retry_attempts - 1:  # Last attempt
                    if self.fallback_enabled:
                        logger.info(f"🔄 {self.tool_name}: Using fallback data")
                        return self._get_fallback_data(**kwargs)
                    else:
                        return ToolResponse(
                            data={"error": str(e)},
                            status=ToolStatus.ERROR,
                            confidence=0.0,
                            source=self.tool_name,
                            timestamp=datetime.now(),
                            warnings=[f"All {self.retry_attempts} attempts failed"],
                            metadata={"final_error": str(e)}
                        )
                        
                await asyncio.sleep(1 * (attempt + 1))  # Exponential backoff

    async def _make_api_request(self, url: str, method: str = "GET", 
                               headers: Dict = None, params: Dict = None, 
                               json_data: Dict = None) -> Dict[str, Any]:
        """Helper method for making HTTP requests"""
        if headers is None:
            headers = {}
            
        timeout = aiohttp.ClientTimeout(total=self.timeout_seconds)
        
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                json=json_data
            ) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    raise Exception(f"API request failed: {response.status} - {await response.text()}")
