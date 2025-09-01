# src/tools/government_schemes_tool.py
import os
from src.core.base_tool import BaseTool
from typing import Dict, Any, List

class GovernmentSchemesTool(BaseTool):
    def __init__(self):
        super().__init__("GovernmentSchemesTool")
        self.required_params = ["farmer_category", "state", "crop_type"]
        self.optional_params = ["land_size", "income_level", "caste_category"]
        self.api_key = os.getenv("INDIA_GOV_API_KEY")
        
    async def _fetch_real_data(self, farmer_category: str, state: str, crop_type: str, **kwargs) -> Dict[str, Any]:
        """
        Query government schemes database and check eligibility
        API Documentation: https://api.data.gov.in/
        """
        if not self.api_key:
            raise Exception("INDIA_GOV_API_KEY not configured. Get key from https://api.data.gov.in/")
        
        land_size = kwargs.get("land_size", 0)
        income_level = kwargs.get("income_level", 0)
        caste_category = kwargs.get("caste_category", "general")
        
        try:
            # Primary: Open Government Data Platform India
            schemes_url = "https://api.data.gov.in/resource/agricultural-schemes"
            params = {
                "api-key": self.api_key,
                "format": "json",
                "filters[state]": state,
                "filters[category]": farmer_category,
                "limit": 50
            }
            
            response = await self._make_api_request(
                url=schemes_url,
                params=params
            )
            
            # Process and filter schemes based on eligibility
            eligible_schemes = []
            for scheme in response.get("records", []):
                eligibility = self._check_scheme_eligibility(
                    scheme, farmer_category, land_size, income_level, caste_category, crop_type
                )
                
                if eligibility["eligible"]:
                    eligible_schemes.append({
                        "scheme_name": scheme.get("scheme_name"),
                        "scheme_code": scheme.get("scheme_code"),
                        "description": scheme.get("description"),
                        "benefits": scheme.get("benefits"),
                        "eligibility_criteria": scheme.get("eligibility"),
                        "application_process": scheme.get("application_process"),
                        "required_documents": scheme.get("documents", []),
                        "subsidy_amount": scheme.get("subsidy_amount"),
                        "application_deadline": scheme.get("deadline"),
                        "contact_office": scheme.get("contact_details"),
                        "online_application_link": scheme.get("application_link"),
                        "eligibility_match": eligibility["match_score"]
                    })
            
            return {
                "eligible_schemes": eligible_schemes,
                "total_schemes_found": len(eligible_schemes),
                "state": state,
                "farmer_category": farmer_category,
                "priority_applications": [
                    scheme for scheme in eligible_schemes 
                    if scheme.get("application_deadline") and self._is_deadline_approaching(scheme["application_deadline"])
                ],
                "application_deadlines": {
                    scheme["scheme_name"]: scheme.get("application_deadline")
                    for scheme in eligible_schemes
                    if scheme.get("application_deadline")
                },
                "expected_benefits": {
                    scheme["scheme_name"]: scheme.get("subsidy_amount", "Not specified")
                    for scheme in eligible_schemes
                },
                "data_source": "india_government_api"
            }
            
        except Exception as e:
            # Secondary: State-specific portal APIs
            try:
                state_portal_urls = {
                    "tamil_nadu": "https://api.tn.gov.in/agriculture/schemes",
                    "punjab": "https://api.punjab.gov.in/agriculture/schemes",
                    "karnataka": "https://api.karnataka.gov.in/agriculture/schemes",
                    "maharashtra": "https://api.maharashtra.gov.in/agriculture/schemes"
                }
                
                state_url = state_portal_urls.get(state.lower().replace(" ", "_"))
                if state_url:
                    state_key = os.getenv(f"{state.upper()}_API_KEY")
                    if state_key:
                        response = await self._make_api_request(
                            url=state_url,
                            params={
                                "category": farmer_category,
                                "crop": crop_type,
                                "api_key": state_key
                            }
                        )
                        
                        return {
                            "eligible_schemes": response.get("schemes", []),
                            "data_source": f"{state}_state_portal"
                        }
                        
            except Exception as e2:
                # Tertiary: Manual scheme database (pre-loaded data)
                try:
                    # This would be a local database of common schemes
                    common_schemes = self._get_common_schemes_by_state(state, farmer_category)
                    
                    return {
                        "eligible_schemes": common_schemes,
                        "data_source": "local_database",
                        "note": "Limited scheme data - recommend visiting local agriculture office"
                    }
                    
                except Exception as e3:
                    raise Exception(f"All scheme APIs failed. Government: {str(e)}, State: {str(e2)}, Local: {str(e3)}")
    
    def _check_scheme_eligibility(self, scheme: Dict, farmer_category: str, 
                                 land_size: float, income_level: float, 
                                 caste_category: str, crop_type: str) -> Dict[str, Any]:
        """Check if farmer is eligible for a specific scheme"""
        eligibility = {"eligible": False, "match_score": 0}
        
        # Basic eligibility checks
        scheme_categories = scheme.get("target_categories", [])
        if farmer_category in scheme_categories:
            eligibility["match_score"] += 30
            
        # Land size criteria
        max_land = scheme.get("max_land_holding", float('inf'))
        min_land = scheme.get("min_land_holding", 0)
        if min_land <= land_size <= max_land:
            eligibility["match_score"] += 25
            
        # Income criteria
        max_income = scheme.get("max_annual_income", float('inf'))
        if income_level <= max_income:
            eligibility["match_score"] += 20
            
        # Crop type relevance
        scheme_crops = scheme.get("applicable_crops", [])
        if not scheme_crops or crop_type in scheme_crops:
            eligibility["match_score"] += 15
            
        # Caste category (for reserved schemes)
        scheme_castes = scheme.get("caste_categories", ["general"])
        if caste_category in scheme_castes:
            eligibility["match_score"] += 10
            
        eligibility["eligible"] = eligibility["match_score"] >= 50
        return eligibility
    
    def _is_deadline_approaching(self, deadline: str) -> bool:
        """Check if application deadline is approaching (within 30 days)"""
        try:
            from datetime import datetime, timedelta
            deadline_date = datetime.strptime(deadline, "%Y-%m-%d")
            today = datetime.now()
            return (deadline_date - today).days <= 30
        except:
            return False
    
    def _get_common_schemes_by_state(self, state: str, farmer_category: str) -> List[Dict]:
        """Fallback database of common agricultural schemes"""
        common_schemes = [
            {
                "scheme_name": "PM-KISAN",
                "description": "Income support to farmer families",
                "benefits": "₹6000 per year in 3 installments",
                "eligibility_criteria": "All landholding farmer families",
                "application_process": "Online registration on pmkisan.gov.in"
            },
            {
                "scheme_name": "Crop Insurance (PMFBY)",
                "description": "Crop insurance for natural calamities",
                "benefits": "Premium subsidy up to 95%",
                "eligibility_criteria": "All farmers growing notified crops"
            }
        ]
        return common_schemes
        
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["eligible_schemes", "state", "farmer_category"]
        return all(field in data for field in required_fields) and \
               isinstance(data["eligible_schemes"], list)
