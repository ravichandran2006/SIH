# src/tools/financial_advisory_tool.py
import os
from src.core.base_tool import BaseTool
from typing import Dict, Any
import random
from datetime import datetime, timedelta

class FinancialAdvisoryTool(BaseTool):
    def __init__(self):
        super().__init__("FinancialAdvisoryTool")
        self.required_params = ["farm_expenses", "expected_yield", "market_prices"]
        self.optional_params = ["crop_type", "field_size_ha", "investment_plans"]
        self.use_mock_data = os.getenv("USE_MOCK_DATA", "true").lower() == "true"
        
    async def _fetch_real_data(self, farm_expenses: Dict, expected_yield: float, 
                             market_prices: Dict, **kwargs) -> Dict[str, Any]:
        """
        Calculate profitability, ROI, and financial recommendations
        """
        
        # 🎯 MOCK DATA MODE (Development/Testing)
        if self.use_mock_data:
            return await self._handle_mock_financial_analysis(
                farm_expenses, expected_yield, market_prices, **kwargs
            )
        
        # 💰 REAL API MODE (Production)
        crop_type = kwargs.get("crop_type", "rice")
        field_size_ha = kwargs.get("field_size_ha", 1.0)
        
        try:
            # Primary: Agricultural finance APIs and insurance integration
            financial_analysis = await self._real_financial_analysis(
                farm_expenses, expected_yield, market_prices, crop_type, field_size_ha
            )
            
            return financial_analysis
            
        except Exception as e:
            raise Exception(f"Financial analysis failed: {str(e)}")
    
    async def _handle_mock_financial_analysis(self, farm_expenses: Dict, expected_yield: float, 
                                            market_prices: Dict, **kwargs) -> Dict[str, Any]:
        """🎯 COMPREHENSIVE MOCK FINANCIAL ANALYSIS"""
        
        crop_type = kwargs.get("crop_type", "rice")
        field_size_ha = kwargs.get("field_size_ha", 1.0)
        
        # Calculate basic financials
        total_expenses = sum(farm_expenses.values())
        current_price = market_prices.get("current_price", 2000)  # INR per quintal
        gross_income = expected_yield * current_price * field_size_ha
        net_profit = gross_income - total_expenses
        roi_percentage = (net_profit / total_expenses) * 100 if total_expenses > 0 else 0
        
        # Generate comprehensive mock analysis
        analysis = {
            "profitability_analysis": {
                "total_expenses": round(total_expenses, 2),
                "gross_income": round(gross_income, 2),
                "net_profit": round(net_profit, 2),
                "roi_percentage": round(roi_percentage, 2),
                "profit_per_hectare": round(net_profit / field_size_ha, 2),
                "break_even_yield": round(total_expenses / current_price, 2),
                "break_even_price": round(total_expenses / expected_yield, 2) if expected_yield > 0 else 0
            },
            "cost_breakdown_analysis": {
                "seed_percentage": round((farm_expenses.get("seeds", 0) / total_expenses) * 100, 1),
                "fertilizer_percentage": round((farm_expenses.get("fertilizer", 0) / total_expenses) * 100, 1),
                "labor_percentage": round((farm_expenses.get("labor", 0) / total_expenses) * 100, 1),
                "irrigation_percentage": round((farm_expenses.get("irrigation", 0) / total_expenses) * 100, 1),
                "other_percentage": round(((total_expenses - sum([
                    farm_expenses.get("seeds", 0),
                    farm_expenses.get("fertilizer", 0),
                    farm_expenses.get("labor", 0),
                    farm_expenses.get("irrigation", 0)
                ])) / total_expenses) * 100, 1)
            },
            "cost_optimization_recommendations": [
                {
                    "category": "fertilizer",
                    "current_cost": farm_expenses.get("fertilizer", 0),
                    "potential_savings": round(farm_expenses.get("fertilizer", 0) * 0.15, 2),
                    "recommendation": "Use soil test-based fertilizer application",
                    "implementation": "Reduce 15% fertilizer cost through precision application"
                },
                {
                    "category": "irrigation",
                    "current_cost": farm_expenses.get("irrigation", 0),
                    "potential_savings": round(farm_expenses.get("irrigation", 0) * 0.25, 2),
                    "recommendation": "Install drip irrigation system",
                    "implementation": "Save 25% water costs with drip irrigation"
                },
                {
                    "category": "labor",
                    "current_cost": farm_expenses.get("labor", 0),
                    "potential_savings": round(farm_expenses.get("labor", 0) * 0.10, 2),
                    "recommendation": "Use machinery for selected operations",
                    "implementation": "Mechanize harvesting to reduce labor cost"
                }
            ],
            "revenue_optimization": {
                "current_revenue": round(gross_income, 2),
                "quality_premium_potential": round(gross_income * 0.15, 2),
                "direct_marketing_benefit": round(gross_income * 0.20, 2),
                "value_addition_potential": round(gross_income * 0.30, 2),
                "recommendations": [
                    "Focus on quality improvement for 15% price premium",
                    "Direct marketing can increase revenue by 20%",
                    "Value addition (processing) can boost income by 30%"
                ]
            },
            "risk_analysis": {
                "price_volatility_risk": self._calculate_mock_price_risk(crop_type, current_price),
                "yield_risk": self._calculate_mock_yield_risk(crop_type, expected_yield),
                "weather_risk": self._generate_weather_risk_analysis(crop_type),
                "overall_risk_score": round(random.uniform(0.3, 0.7), 2),  # 0-1 scale
                "risk_mitigation_strategies": [
                    "Diversify crops to reduce market risk",
                    "Use weather-based crop insurance",
                    "Forward selling contracts for price stability",
                    "Maintain emergency fund (10% of total expenses)"
                ]
            },
            "insurance_recommendations": {
                "crop_insurance": {
                    "scheme": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
                    "premium_amount": round(gross_income * 0.02, 2),  # 2% of sum insured
                    "coverage_amount": round(gross_income, 2),
                    "benefits": "Protection against natural calamities, pests, diseases"
                },
                "livestock_insurance": {
                    "recommended": farm_expenses.get("livestock", 0) > 0,
                    "premium_estimate": round(farm_expenses.get("livestock", 0) * 0.03, 2)
                }
            },
            "loan_and_credit_analysis": {
                "current_debt_service": farm_expenses.get("loan_interest", 0),
                "debt_to_income_ratio": round((farm_expenses.get("loan_interest", 0) / gross_income) * 100, 1) if gross_income > 0 else 0,
                "credit_utilization": round(random.uniform(40, 80), 1),  # Mock percentage
                "recommendations": [
                    "Maintain debt-to-income ratio below 30%",
                    "Consider crop loan for working capital",
                    "Explore subsidized loans for farm mechanization"
                ],
                "available_schemes": [
                    {
                        "scheme": "Kisan Credit Card (KCC)",
                        "interest_rate": "7% (with subsidy)",
                        "purpose": "Working capital for crop cultivation",
                        "max_amount": "Based on land holding and cropping pattern"
                    },
                    {
                        "scheme": "Agriculture Infrastructure Fund",
                        "interest_rate": "3% subvention available",
                        "purpose": "Post-harvest infrastructure development",
                        "max_amount": "Up to ₹2 crore"
                    }
                ]
            },
            "investment_recommendations": {
                "high_priority": [
                    {
                        "investment": "Soil Testing",
                        "cost": 500,
                        "payback_period": "1 season",
                        "roi_estimate": "200-300%",
                        "justification": "Optimize fertilizer use and reduce costs"
                    },
                    {
                        "investment": "Quality Seeds",
                        "cost": round(farm_expenses.get("seeds", 0) * 1.2, 2),
                        "payback_period": "1 season",
                        "roi_estimate": "150-200%",
                        "justification": "Higher yield and disease resistance"
                    }
                ],
                "medium_priority": [
                    {
                        "investment": "Drip Irrigation System",
                        "cost": round(field_size_ha * 50000, 2),
                        "payback_period": "3-4 seasons",
                        "roi_estimate": "120-150%",
                        "justification": "Water saving and yield improvement"
                    }
                ],
                "long_term": [
                    {
                        "investment": "Farm Mechanization",
                        "cost": round(field_size_ha * 100000, 2),
                        "payback_period": "5-7 years",
                        "roi_estimate": "110-130%",
                        "justification": "Reduced labor dependency and timely operations"
                    }
                ]
            },
            "cash_flow_projection": self._generate_cash_flow_projection(
                total_expenses, gross_income, crop_type
            ),
            "benchmark_comparison": {
                "regional_average_yield": round(expected_yield * random.uniform(0.8, 1.2), 2),
                "regional_average_cost": round(total_expenses * random.uniform(0.9, 1.1), 2),
                "your_performance": "above_average" if roi_percentage > 25 else "average" if roi_percentage > 10 else "below_average",
                "improvement_potential": round(abs(25 - roi_percentage), 1) if roi_percentage < 25 else 0
            },
            "sustainability_score": {
                "economic": round(random.uniform(60, 85), 1),
                "environmental": round(random.uniform(55, 80), 1),
                "social": round(random.uniform(65, 90), 1),
                "overall": round(random.uniform(60, 85), 1),
                "improvement_suggestions": [
                    "Adopt organic practices for environmental score",
                    "Diversify income sources for economic stability",
                    "Participate in farmer groups for social benefits"
                ]
            },
            "data_source": "mock_financial_engine",
            "analysis_date": datetime.now().isoformat(),
            "note": "💰 MOCK FINANCIAL ANALYSIS - Connect to real financial APIs for live data"
        }
        
        # Store analysis for historical tracking
        await self._store_mock_analysis(kwargs.get("farmer_id", "unknown"), analysis)
        
        return analysis
    
    def _calculate_mock_price_risk(self, crop_type: str, current_price: float) -> Dict[str, Any]:
        """Calculate mock price volatility risk"""
        
        # Mock historical price data
        price_variations = {
            "rice": {"volatility": 15, "seasonal_low": 0.85, "seasonal_high": 1.25},
            "wheat": {"volatility": 20, "seasonal_low": 0.80, "seasonal_high": 1.30},
            "cotton": {"volatility": 25, "seasonal_low": 0.75, "seasonal_high": 1.40},
            "sugarcane": {"volatility": 10, "seasonal_low": 0.90, "seasonal_high": 1.15}
        }
        
        crop_risk = price_variations.get(crop_type, price_variations["rice"])
        
        return {
            "volatility_percentage": crop_risk["volatility"],
            "expected_price_range": {
                "low": round(current_price * crop_risk["seasonal_low"], 2),
                "high": round(current_price * crop_risk["seasonal_high"], 2)
            },
            "risk_level": "high" if crop_risk["volatility"] > 20 else "moderate" if crop_risk["volatility"] > 15 else "low",
            "recommendation": f"Consider forward contracts to hedge against {crop_risk['volatility']}% price volatility"
        }
    
    def _calculate_mock_yield_risk(self, crop_type: str, expected_yield: float) -> Dict[str, Any]:
        """Calculate mock yield risk analysis"""
        
        yield_risks = {
            "rice": {"weather_risk": 20, "pest_risk": 15, "disease_risk": 10},
            "wheat": {"weather_risk": 25, "pest_risk": 20, "disease_risk": 15},
            "cotton": {"weather_risk": 30, "pest_risk": 25, "disease_risk": 20},
            "sugarcane": {"weather_risk": 15, "pest_risk": 10, "disease_risk": 8}
        }
        
        risks = yield_risks.get(crop_type, yield_risks["rice"])
        total_risk = sum(risks.values())
        
        return {
            "yield_risk_factors": risks,
            "total_yield_risk_percentage": total_risk,
            "probable_yield_range": {
                "pessimistic": round(expected_yield * (1 - total_risk/100), 2),
                "optimistic": round(expected_yield * (1 + total_risk/200), 2)  # Half the downside risk as upside
            },
            "risk_level": "high" if total_risk > 50 else "moderate" if total_risk > 30 else "low",
            "mitigation_strategies": [
                "Use weather-resistant varieties",
                "Implement IPM practices",
                "Diversify planting dates"
            ]
        }
    
    def _generate_weather_risk_analysis(self, crop_type: str) -> Dict[str, Any]:
        """Generate weather-specific risk analysis"""
        
        return {
            "drought_risk": round(random.uniform(20, 40), 1),
            "flood_risk": round(random.uniform(10, 25), 1),
            "hail_risk": round(random.uniform(5, 15), 1),
            "extreme_temperature_risk": round(random.uniform(15, 30), 1),
            "critical_growth_stages": [
                "flowering_stage",
                "grain_filling_stage"
            ],
            "insurance_coverage_recommended": True,
            "weather_monitoring_importance": "high"
        }
    
    def _generate_cash_flow_projection(self, expenses: float, income: float, crop_type: str) -> Dict[str, Any]:
        """Generate 12-month cash flow projection"""
        
        # Mock seasonal cash flow pattern
        seasonal_patterns = {
            "rice": {
                "expense_months": [1, 2, 3, 4],  # Kharif preparation
                "income_months": [10, 11, 12]    # Harvest season
            },
            "wheat": {
                "expense_months": [10, 11, 12, 1],  # Rabi preparation
                "income_months": [4, 5, 6]          # Harvest season
            }
        }
        
        pattern = seasonal_patterns.get(crop_type, seasonal_patterns["rice"])
        
        monthly_flow = {}
        for month in range(1, 13):
            if month in pattern["expense_months"]:
                monthly_flow[f"month_{month}"] = -round(expenses / len(pattern["expense_months"]), 2)
            elif month in pattern["income_months"]:
                monthly_flow[f"month_{month}"] = round(income / len(pattern["income_months"]), 2)
            else:
                monthly_flow[f"month_{month}"] = 0
        
        return {
            "monthly_cash_flow": monthly_flow,
            "cumulative_cash_flow": self._calculate_cumulative_flow(monthly_flow),
            "cash_deficit_months": [month for month, flow in monthly_flow.items() if flow < 0],
            "working_capital_needed": round(abs(min(monthly_flow.values())) * 1.2, 2)
        }
    
    def _calculate_cumulative_flow(self, monthly_flow: Dict) -> Dict[str, float]:
        """Calculate cumulative cash flow"""
        
        cumulative = {}
        running_total = 0
        
        for month in sorted(monthly_flow.keys()):
            running_total += monthly_flow[month]
            cumulative[month] = round(running_total, 2)
        
        return cumulative
    
    async def _store_mock_analysis(self, farmer_id: str, analysis: Dict):
        """Store mock analysis for historical tracking"""
        
        import json
        
        analysis_dir = os.path.join(os.getcwd(), "data", "financial_analysis")
        os.makedirs(analysis_dir, exist_ok=True)
        
        analysis_file = os.path.join(analysis_dir, f"financial_{farmer_id}.json")
        
        try:
            with open(analysis_file, 'r') as f:
                history = json.load(f)
        except FileNotFoundError:
            history = {"analyses": []}
        
        history["analyses"].append({
            "timestamp": datetime.now().isoformat(),
            "analysis": analysis
        })
        
        # Keep only last 12 analyses
        history["analyses"] = history["analyses"][-12:]
        
        with open(analysis_file, 'w') as f:
            json.dump(history, f, indent=2)
    
    async def _real_financial_analysis(self, farm_expenses: Dict, expected_yield: float, 
                                     market_prices: Dict, crop_type: str, field_size_ha: float) -> Dict[str, Any]:
        """Real financial analysis with API integrations (Production)"""
        
        # This would integrate with:
        # 1. PMFBY API for crop insurance data
        # 2. NABARD API for loan schemes
        # 3. AgMarkNet for historical price data
        # 4. Banks APIs for credit analysis
        
        try:
            # Primary: Crop Insurance API integration
            insurance_url = "https://api.pmfby.gov.in/crop-insurance"
            insurance_data = await self._make_api_request(
                url=insurance_url,
                params={
                    "crop": crop_type,
                    "state": "Karnataka",  # Would be from farmer profile
                    "season": "Kharif2024"
                }
            )
            
            # Secondary: NABARD loan schemes
            nabard_url = "https://api.nabard.org/schemes"
            loan_schemes = await self._make_api_request(
                url=nabard_url,
                params={
                    "category": "agriculture",
                    "farmer_type": "small"  # Would be from farmer profile
                }
            )
            
            # Build comprehensive real analysis
            # Implementation would use real API data
            
            return {
                "note": "Real financial analysis would use live API data",
                "data_source": "production_apis"
            }
            
        except Exception as e:
            raise Exception(f"Real financial analysis failed: {str(e)}")
    
    def _validate_response(self, data: Dict) -> bool:
        required_fields = ["profitability_analysis", "cost_optimization_recommendations"]
        return all(field in data for field in required_fields)
