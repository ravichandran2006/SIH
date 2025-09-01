# src/agents/government_schemes_agent.py
from src.core.agent_base import BaseDomainAgent, RecommendationContext, AgentRecommendation
from datetime import datetime, timedelta
from typing import Dict, Any, List

class GovernmentSchemesAgent(BaseDomainAgent):
    """
    🏛️ Intelligent government schemes and policy advisory agent
    Handles: scheme eligibility, application guidance, subsidy optimization, policy updates
    """
    
    def __init__(self, tools_registry: Dict):
        required_tools = [
            "government_schemes", "farmer_memory", "financial_advisory"
        ]
        super().__init__("government_schemes", required_tools, tools_registry)
        
        # Major scheme categories and priorities
        self.scheme_categories = {
            "income_support": {"priority": "high", "examples": ["PM-KISAN", "State Income Schemes"]},
            "crop_insurance": {"priority": "high", "examples": ["PMFBY", "Weather Based Crop Insurance"]},
            "input_subsidies": {"priority": "medium", "examples": ["Fertilizer Subsidy", "Seed Subsidy"]},
            "infrastructure": {"priority": "medium", "examples": ["PMKSY", "Agriculture Infrastructure Fund"]},
            "technology": {"priority": "medium", "examples": ["Sub-Mission on Agriculture Mechanization"]},
            "credit_support": {"priority": "high", "examples": ["KCC", "Interest Subvention"]},
            "market_linkage": {"priority": "medium", "examples": ["eNAM", "Agriculture Marketing"]},
            "organic_farming": {"priority": "low", "examples": ["PKVY", "Organic Certification"]}
        }
        
        # Eligibility criteria mapping
        self.eligibility_criteria = {
            "land_size": {"small": 2.0, "marginal": 1.0, "large": 10.0},  # hectares
            "income_limits": {"small": 300000, "marginal": 200000},  # INR per annum
            "age_limits": {"youth": 35, "senior": 60},
            "gender_specific": ["women_farmer", "general"],
            "category_specific": ["sc_st", "obc", "general"]
        }
        
        print("🏛️ GovernmentSchemesAgent initialized with policy expertise")
    
    async def generate_recommendation(self, context: RecommendationContext) -> AgentRecommendation:
        """📋 Generate comprehensive government schemes recommendations"""
        
        self.status = "processing"
        start_time = datetime.now()
        
        try:
            print(f"🏛️ GovernmentSchemesAgent: Analyzing scheme opportunities {context.triggered_by}")
            
            # Step 1: Comprehensive scheme eligibility assessment
            eligibility_assessment = await self._assess_scheme_eligibility(context)
            
            # Step 2: Scheme prioritization and benefits analysis
            scheme_analysis = await self._analyze_scheme_benefits(eligibility_assessment, context)
            
            # Step 3: Application process guidance
            application_guidance = await self._create_application_guidance(scheme_analysis, context)
            
            # Step 4: Timeline and deadline management
            timeline_management = await self._create_timeline_management_plan(scheme_analysis, context)
            
            # Step 5: Documentation and compliance requirements
            compliance_plan = await self._create_compliance_plan(scheme_analysis, context)
            
            # Calculate confidence based on eligibility match and data completeness
            tool_responses = [eligibility_assessment, scheme_analysis, application_guidance]
            confidence = self._calculate_confidence(tool_responses, 0.88)  # High confidence for govt schemes
            
            recommendation = AgentRecommendation(
                recommendation_id=f"govt_schemes_{context.farmer_id}_{int(datetime.now().timestamp())}",
                domain="government_schemes",
                priority=self._determine_priority_level(context.triggered_by, eligibility_assessment),
                primary_action=application_guidance["priority_application"],
                detailed_guidance={
                    "eligibility_assessment": eligibility_assessment,
                    "scheme_analysis": scheme_analysis,
                    "application_guidance": application_guidance,
                    "timeline_management": timeline_management,
                    "compliance_plan": compliance_plan,
                    "documentation_checklist": self._create_documentation_checklist(scheme_analysis),
                    "follow_up_schedule": self._create_follow_up_schedule(application_guidance),
                    "troubleshooting_guide": self._create_troubleshooting_guide()
                },
                confidence=confidence,
                estimated_impact="HIGH",  # Government schemes typically have high impact
                implementation_timeline=timeline_management["implementation_schedule"],
                cost_estimate={"application_costs": 500, "documentation_costs": 300, "total": 800},
                success_metrics=[
                    "Successful scheme applications submitted",
                    "Subsidy benefits received",
                    "Compliance requirements met",
                    "Timeline adherence achieved",
                    "Maximum eligible benefits captured"
                ],
                follow_up_required=True,
                generated_at=datetime.now(),
                expires_at=datetime.now() + timedelta(days=30)  # Scheme deadlines are critical
            )
            
            # Log successful processing
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            await self._log_agent_action(
                "government_schemes_recommendation_generated",
                context,
                {
                    "summary": application_guidance["priority_application"],
                    "confidence": confidence,
                    "processing_time": processing_time,
                    "eligible_schemes_count": len(eligibility_assessment.get("eligible_schemes", [])),
                    "total_potential_benefits": scheme_analysis.get("total_potential_benefits", 0)
                }
            )
            
            self.status = "completed"
            return recommendation
            
        except Exception as e:
            self.status = "error"
            await self._log_agent_action(
                "government_schemes_processing_failed",
                context,
                {"error": str(e), "triggers": context.triggered_by},
                success=False
            )
            raise Exception(f"GovernmentSchemesAgent failed: {str(e)}")
    
    async def _assess_scheme_eligibility(self, context: RecommendationContext) -> Dict[str, Any]:
        """🔍 Comprehensive scheme eligibility assessment"""
        
        eligibility_assessment = {
            "eligible_schemes": [],
            "partially_eligible": [],
            "eligibility_score": 0,
            "farmer_profile": {},
            "missing_requirements": {}
        }
        
        farmer_context = context.relevant_data["farmer_context"]
        
        # Extract farmer profile for eligibility assessment
        farmer_profile = {
            "land_size_ha": farmer_context.farm_details.get("total_land_ha", 1.0),
            "farmer_category": farmer_context.farm_details.get("farmer_category", "small"),
            "crop_types": farmer_context.farm_details.get("crops_grown", ["rice"]),
            "state": farmer_context.location.get("state", "Karnataka"),
            "district": farmer_context.location.get("district", "Bangalore Rural"),
            "caste_category": farmer_context.farm_details.get("caste_category", "general"),
            "annual_income": farmer_context.farm_details.get("annual_income", 150000),
            "age": farmer_context.farm_details.get("age", 40),
            "gender": farmer_context.farm_details.get("gender", "male")
        }
        
        eligibility_assessment["farmer_profile"] = farmer_profile
        
        # Get scheme eligibility analysis
        if "government_schemes" in self.tools:
            schemes_result = await self.tools["government_schemes"].execute(
                farmer_category=farmer_profile["farmer_category"],
                state=farmer_profile["state"],
                crop_type=farmer_profile["crop_types"][0] if farmer_profile["crop_types"] else "rice",
                land_size=farmer_profile["land_size_ha"],
                income_level=farmer_profile["annual_income"],
                caste_category=farmer_profile["caste_category"]
            )
            eligibility_assessment.update(schemes_result.data)
        
        # Assess eligibility for major universal schemes
        universal_schemes = self._assess_universal_schemes(farmer_profile)
        eligibility_assessment["universal_schemes"] = universal_schemes
        
        # Calculate overall eligibility score
        total_schemes = len(eligibility_assessment.get("eligible_schemes", [])) + len(universal_schemes)
        eligibility_assessment["eligibility_score"] = min(100, total_schemes * 10)  # Max 100
        
        return eligibility_assessment
    
    def _assess_universal_schemes(self, farmer_profile: Dict) -> List[Dict]:
        """Assess eligibility for universal/major schemes available to most farmers"""
        
        universal_schemes = []
        
        # PM-KISAN (universal for landholding farmers)
        if farmer_profile.get("land_size_ha", 0) > 0:
            universal_schemes.append({
                "scheme_name": "PM-KISAN",
                "eligibility": "eligible",
                "benefit_amount": "₹6,000 per year",
                "payment_schedule": "3 installments of ₹2,000",
                "requirements": ["Land ownership documents", "Aadhaar", "Bank account"],
                "application_status": "priority_high"
            })
        
        # Crop Insurance (PMFBY) - available to all farmers
        universal_schemes.append({
            "scheme_name": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
            "eligibility": "eligible",
            "benefit_amount": "Crop loss coverage up to sum insured",
            "premium_subsidy": "Government pays 85-95% of premium",
            "requirements": ["Land documents", "Crop details", "Bank account"],
            "application_status": "priority_high"
        })
        
        # Kisan Credit Card - available to all farmers
        universal_schemes.append({
            "scheme_name": "Kisan Credit Card (KCC)",
            "eligibility": "eligible",
            "benefit_amount": "Credit limit based on land and cropping pattern",
            "interest_rate": "7% with 3% subvention (effective 4%)",
            "requirements": ["Land documents", "Identity proof", "Income proof"],
            "application_status": "priority_medium"
        })
        
        # State-specific income support (if applicable)
        state_specific = self._get_state_specific_schemes(farmer_profile["state"])
        universal_schemes.extend(state_specific)
        
        return universal_schemes
    
    def _get_state_specific_schemes(self, state: str) -> List[Dict]:
        """Get major state-specific schemes"""
        
        state_schemes = {
            "Karnataka": [
                {
                    "scheme_name": "Raita Bandhu",
                    "benefit_amount": "₹4,000 per acre per season",
                    "eligibility": "All farmers with land records",
                    "application_status": "priority_high"
                }
            ],
            "Telangana": [
                {
                    "scheme_name": "Rythu Bandhu",
                    "benefit_amount": "₹5,000 per acre per season", 
                    "eligibility": "Land owning farmers",
                    "application_status": "priority_high"
                }
            ],
            "Odisha": [
                {
                    "scheme_name": "KALIA",
                    "benefit_amount": "₹5,000 per family per season",
                    "eligibility": "Small and marginal farmers",
                    "application_status": "priority_high"
                }
            ],
            "West Bengal": [
                {
                    "scheme_name": "Krishak Bandhu",
                    "benefit_amount": "₹5,000 per acre per year",
                    "eligibility": "All farmers",
                    "application_status": "priority_high"
                }
            ]
        }
        
        return state_schemes.get(state, [])
    
    async def _analyze_scheme_benefits(self, eligibility_assessment: Dict, 
                                     context: RecommendationContext) -> Dict[str, Any]:
        """💰 Analyze potential benefits and prioritize schemes"""
        
        scheme_analysis = {
            "prioritized_schemes": [],
            "total_potential_benefits": 0,
            "immediate_benefits": [],
            "long_term_benefits": [],
            "application_difficulty": {},
            "benefit_timeline": {}
        }
        
        all_eligible_schemes = (eligibility_assessment.get("eligible_schemes", []) + 
                               eligibility_assessment.get("universal_schemes", []))
        
        # Analyze and prioritize each scheme
        for scheme in all_eligible_schemes:
            scheme_name = scheme.get("scheme_name", "Unknown")
            
            analysis = {
                "scheme_name": scheme_name,
                "category": self._categorize_scheme(scheme_name),
                "priority_score": self._calculate_scheme_priority(scheme, context),
                "financial_benefit": self._extract_financial_benefit(scheme),
                "application_complexity": self._assess_application_complexity(scheme),
                "success_probability": self._estimate_success_probability(scheme, eligibility_assessment),
                "timeline_to_benefit": self._estimate_benefit_timeline(scheme_name)
            }
            
            scheme_analysis["prioritized_schemes"].append(analysis)
        
        # Sort by priority score
        scheme_analysis["prioritized_schemes"].sort(
            key=lambda x: x["priority_score"], reverse=True
        )
        
        # Calculate totals
        scheme_analysis["total_potential_benefits"] = sum(
            scheme["financial_benefit"] for scheme in scheme_analysis["prioritized_schemes"]
        )
        
        # Categorize by timeline
        scheme_analysis["immediate_benefits"] = [
            scheme for scheme in scheme_analysis["prioritized_schemes"]
            if scheme["timeline_to_benefit"] <= 30  # days
        ]
        
        scheme_analysis["long_term_benefits"] = [
            scheme for scheme in scheme_analysis["prioritized_schemes"]
            if scheme["timeline_to_benefit"] > 90
        ]
        
        return scheme_analysis
    
    def _categorize_scheme(self, scheme_name: str) -> str:
        """Categorize scheme by type"""
        
        name_lower = scheme_name.lower()
        
        if any(keyword in name_lower for keyword in ["kisan", "income", "support", "bandhu"]):
            return "income_support"
        elif any(keyword in name_lower for keyword in ["insurance", "bima", "crop"]):
            return "crop_insurance"  
        elif any(keyword in name_lower for keyword in ["credit", "kcc", "loan"]):
            return "credit_support"
        elif any(keyword in name_lower for keyword in ["infrastructure", "irrigation", "pmksy"]):
            return "infrastructure"
        else:
            return "general"
    
    def _calculate_scheme_priority(self, scheme: Dict, context: RecommendationContext) -> float:
        """Calculate priority score for scheme (0-100)"""
        
        priority_score = 50  # Base score
        
        # High priority for income support schemes
        if "kisan" in scheme.get("scheme_name", "").lower():
            priority_score += 25
        
        # High priority for insurance schemes during risky periods
        if "insurance" in scheme.get("scheme_name", "").lower():
            priority_score += 20
        
        # Boost priority for high financial benefits
        financial_benefit = self._extract_financial_benefit(scheme)
        if financial_benefit > 10000:
            priority_score += 15
        elif financial_benefit > 5000:
            priority_score += 10
        
        # Boost for easy application process
        if scheme.get("application_status") == "priority_high":
            priority_score += 10
        
        # Penalize for complex applications
        complexity = self._assess_application_complexity(scheme)
        if complexity == "high":
            priority_score -= 10
        elif complexity == "medium":
            priority_score -= 5
        
        return min(100, max(0, priority_score))
    
    def _extract_financial_benefit(self, scheme: Dict) -> float:
        """Extract numerical financial benefit from scheme description"""
        
        benefit_text = scheme.get("benefit_amount", "") or scheme.get("subsidy_amount", "")
        
        # Extract numbers from benefit description
        import re
        numbers = re.findall(r'₹?(\d+(?:,\d+)*)', benefit_text.replace(",", ""))
        
        if numbers:
            # Take the largest number found
            return float(max(numbers, key=lambda x: float(x)))
        
        # Default estimates based on scheme type
        scheme_name = scheme.get("scheme_name", "").lower()
        if "pm-kisan" in scheme_name or "kisan" in scheme_name:
            return 6000  # PM-KISAN amount
        elif "insurance" in scheme_name:
            return 5000  # Estimated average insurance benefit
        elif "credit" in scheme_name:
            return 50000  # Credit facility value
        else:
            return 2000  # Conservative estimate
    
    def _assess_application_complexity(self, scheme: Dict) -> str:
        """Assess application complexity"""
        
        requirements = scheme.get("requirements", [])
        
        if isinstance(requirements, list):
            req_count = len(requirements)
            if req_count <= 3:
                return "low"
            elif req_count <= 6:
                return "medium"
            else:
                return "high"
        
        # Default assessment based on scheme type
        scheme_name = scheme.get("scheme_name", "").lower()
        if any(keyword in scheme_name for keyword in ["pm-kisan", "income", "direct"]):
            return "low"
        elif any(keyword in scheme_name for keyword in ["insurance", "credit", "loan"]):
            return "medium"
        else:
            return "high"
    
    def _estimate_success_probability(self, scheme: Dict, eligibility_assessment: Dict) -> float:
        """Estimate probability of successful application"""
        
        base_probability = 0.8  # 80% base success rate
        
        # Adjust based on eligibility match
        if scheme in eligibility_assessment.get("eligible_schemes", []):
            base_probability += 0.1
        
        # Adjust based on application complexity
        complexity = self._assess_application_complexity(scheme)
        if complexity == "low":
            base_probability += 0.05
        elif complexity == "high":
            base_probability -= 0.15
        
        # Adjust based on scheme type (some schemes have higher success rates)
        scheme_name = scheme.get("scheme_name", "").lower()
        if "pm-kisan" in scheme_name:
            base_probability += 0.1  # High success rate for PM-KISAN
        
        return min(1.0, max(0.1, base_probability))
    
    def _estimate_benefit_timeline(self, scheme_name: str) -> int:
        """Estimate days to receive benefits after application"""
        
        scheme_timelines = {
            "PM-KISAN": 60,
            "PMFBY": 120,
            "Kisan Credit Card": 30,
            "Raita Bandhu": 90,
            "Rythu Bandhu": 90,
            "KALIA": 90,
            "Krishak Bandhu": 90
        }
        
        # Check for exact matches first
        for scheme_key, timeline in scheme_timelines.items():
            if scheme_key.lower() in scheme_name.lower():
                return timeline
        
        # Default estimates based on scheme type
        name_lower = scheme_name.lower()
        if any(keyword in name_lower for keyword in ["income", "support", "direct"]):
            return 60
        elif any(keyword in name_lower for keyword in ["insurance", "bima"]):
            return 120
        elif any(keyword in name_lower for keyword in ["credit", "loan"]):
            return 30
        else:
            return 90  # Default
    
    async def _create_application_guidance(self, scheme_analysis: Dict, 
                                         context: RecommendationContext) -> Dict[str, Any]:
        """📋 Create detailed application guidance"""
        
        top_schemes = scheme_analysis["prioritized_schemes"][:5]  # Top 5 schemes
        
        guidance = {
            "priority_application": "",
            "application_sequence": [],
            "required_documents": {},
            "application_channels": {},
            "step_by_step_guides": {},
            "common_mistakes": [],
            "success_tips": []
        }
        
        # Determine priority application
        if top_schemes:
            priority_scheme = top_schemes[0]["scheme_name"]
            guidance["priority_application"] = f"Apply for {priority_scheme} first - highest priority and benefit"
        
        # Create application sequence
        guidance["application_sequence"] = [
            {
                "order": i+1,
                "scheme_name": scheme["scheme_name"],
                "reason": f"Priority score: {scheme['priority_score']}, Benefit: ₹{scheme['financial_benefit']}",
                "timeline": f"{scheme['timeline_to_benefit']} days to benefit"
            }
            for i, scheme in enumerate(top_schemes)
        ]
        
        # Document requirements for each scheme
        for scheme in top_schemes:
            scheme_name = scheme["scheme_name"]
            guidance["required_documents"][scheme_name] = self._get_scheme_documents(scheme_name)
            guidance["application_channels"][scheme_name] = self._get_application_channels(scheme_name)
            guidance["step_by_step_guides"][scheme_name] = self._create_step_by_step_guide(scheme_name)
        
        # Common mistakes and success tips
        guidance["common_mistakes"] = [
            "Incomplete documentation leading to application rejection",
            "Missing application deadlines",
            "Incorrect information in application forms",
            "Not following up on application status",
            "Applying to ineligible schemes"
        ]
        
        guidance["success_tips"] = [
            "Keep all documents ready before starting application",
            "Apply online whenever possible for faster processing",
            "Take acknowledgment receipts for all submissions",
            "Follow up regularly on application status",
            "Seek help from local agricultural extension officers"
        ]
        
        return guidance
    
    def _get_scheme_documents(self, scheme_name: str) -> List[str]:
        """Get required documents for specific scheme"""
        
        common_documents = ["Aadhaar Card", "Bank Account Details", "Mobile Number"]
        
        scheme_specific_docs = {
            "PM-KISAN": common_documents + [
                "Land ownership documents (Title Deed/Patta)",
                "Survey Settlement Record/Patwari Record", 
                "Self-declaration for smaller holdings"
            ],
            "PMFBY": common_documents + [
                "Land documents", "Crop sowing certificate", 
                "Loan sanction letter (for loanee farmers)",
                "Receipt of premium paid"
            ],
            "Kisan Credit Card": common_documents + [
                "Land documents", "Income certificate",
                "Crop pattern details", "Previous loan history"
            ]
        }
        
        # Check for partial matches
        for scheme_key, docs in scheme_specific_docs.items():
            if scheme_key.lower() in scheme_name.lower():
                return docs
        
        return common_documents + ["Land ownership documents", "Income certificate"]
    
    def _get_application_channels(self, scheme_name: str) -> Dict[str, str]:
        """Get application channels for specific scheme"""
        
        default_channels = {
            "online": "State agriculture portal or PM-KISAN website",
            "offline": "Village Revenue Office or Agriculture Department",
            "mobile": "Mobile app if available",
            "helpline": "State agriculture helpline number"
        }
        
        scheme_specific_channels = {
            "PM-KISAN": {
                "online": "pmkisan.gov.in official website",
                "offline": "Village Patwari or Village Level Entrepreneur (VLE)",
                "mobile": "PM-KISAN mobile app",
                "helpline": "PM-KISAN helpline: 155261"
            },
            "PMFBY": {
                "online": "pmfby.gov.in or respective state portals",
                "offline": "Bank branches, Common Service Centers",
                "mobile": "Crop Insurance mobile app",
                "helpline": "PMFBY toll-free: 14447"
            }
        }
        
        for scheme_key, channels in scheme_specific_channels.items():
            if scheme_key.lower() in scheme_name.lower():
                return channels
        
        return default_channels
    
    def _create_step_by_step_guide(self, scheme_name: str) -> List[Dict]:
        """Create step-by-step application guide"""
        
        # Default generic guide
        generic_guide = [
            {
                "step": 1,
                "action": "Gather required documents",
                "details": "Collect all necessary documents and make photocopies",
                "time_required": "1-2 days"
            },
            {
                "step": 2, 
                "action": "Visit application center or go online",
                "details": "Go to designated office or official website",
                "time_required": "30 minutes"
            },
            {
                "step": 3,
                "action": "Fill application form carefully",
                "details": "Complete all fields accurately, double-check information",
                "time_required": "30 minutes"
            },
            {
                "step": 4,
                "action": "Submit application with documents",
                "details": "Submit form with all required documents",
                "time_required": "15 minutes"
            },
            {
                "step": 5,
                "action": "Get acknowledgment receipt",
                "details": "Collect receipt with application number for tracking",
                "time_required": "5 minutes"
            },
            {
                "step": 6,
                "action": "Track application status",
                "details": "Check status online or follow up regularly",
                "time_required": "Ongoing"
            }
        ]
        
        # PM-KISAN specific guide
        if "pm-kisan" in scheme_name.lower():
            return [
                {
                    "step": 1,
                    "action": "Check eligibility criteria",
                    "details": "Ensure you are a landholding farmer family",
                    "time_required": "10 minutes"
                },
                {
                    "step": 2,
                    "action": "Gather documents",
                    "details": "Aadhaar, bank details, land records",
                    "time_required": "1 day"
                },
                {
                    "step": 3,
                    "action": "Register online at pmkisan.gov.in",
                    "details": "Go to 'Farmers Corner' and click 'New Registration'",
                    "time_required": "15 minutes"
                },
                {
                    "step": 4,
                    "action": "Fill registration form",
                    "details": "Enter Aadhaar, name, bank details, land information",
                    "time_required": "20 minutes"
                },
                {
                    "step": 5,
                    "action": "Submit and verify",
                    "details": "Submit form and check status using application number",
                    "time_required": "5 minutes"
                }
            ]
        
        return generic_guide
    
    async def _create_timeline_management_plan(self, scheme_analysis: Dict, 
                                             context: RecommendationContext) -> Dict[str, Any]:
        """📅 Create timeline and deadline management plan"""
        
        timeline_plan = {
            "immediate_actions": [],  # Next 7 days
            "short_term_actions": [],  # Next 30 days
            "medium_term_actions": [],  # Next 90 days
            "implementation_schedule": {},
            "critical_deadlines": [],
            "reminder_schedule": {}
        }
        
        prioritized_schemes = scheme_analysis.get("prioritized_schemes", [])
        
        # Categorize actions by urgency
        for scheme in prioritized_schemes[:3]:  # Top 3 schemes
            scheme_name = scheme["scheme_name"]
            timeline_days = scheme["timeline_to_benefit"]
            
            if scheme["priority_score"] >= 80:  # High priority
                timeline_plan["immediate_actions"].append({
                    "action": f"Start {scheme_name} application",
                    "deadline": "Within 7 days",
                    "priority": "urgent"
                })
            elif scheme["priority_score"] >= 60:  # Medium priority
                timeline_plan["short_term_actions"].append({
                    "action": f"Prepare documents for {scheme_name}",
                    "deadline": "Within 30 days",
                    "priority": "high"
                })
            else:
                timeline_plan["medium_term_actions"].append({
                    "action": f"Research and apply for {scheme_name}",
                    "deadline": "Within 90 days",
                    "priority": "medium"
                })
        
        # Create implementation schedule
        timeline_plan["implementation_schedule"] = {
            "week_1": "Focus on highest priority scheme applications",
            "week_2_4": "Complete medium priority applications",
            "month_2_3": "Follow up on submitted applications and apply for long-term schemes",
            "ongoing": "Regular status monitoring and renewals"
        }
        
        # Add critical deadlines (mock data - would be real deadline tracking)
        timeline_plan["critical_deadlines"] = [
            {
                "scheme": "PM-KISAN",
                "deadline": "31st March 2025",
                "action": "Ensure registration before financial year end",
                "days_remaining": self._calculate_days_remaining("2025-03-31")
            },
            {
                "scheme": "PMFBY",
                "deadline": "Crop sowing + 2 weeks",
                "action": "Apply within prescribed time after sowing",
                "days_remaining": 45  # Estimated
            }
        ]
        
        return timeline_plan
    
    def _calculate_days_remaining(self, deadline_str: str) -> int:
        """Calculate days remaining to deadline"""
        try:
            deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
            remaining = (deadline - datetime.now()).days
            return max(0, remaining)
        except:
            return 90  # Default estimate
    
    async def _create_compliance_plan(self, scheme_analysis: Dict, 
                                    context: RecommendationContext) -> Dict[str, Any]:
        """📋 Create compliance and documentation plan"""
        
        compliance_plan = {
            "documentation_strategy": {},
            "compliance_checklist": [],
            "renewal_schedule": {},
            "audit_preparation": {},
            "record_keeping": {}
        }
        
        # Documentation strategy
        compliance_plan["documentation_strategy"] = {
            "centralized_filing": "Maintain all scheme documents in organized manner",
            "digital_backup": "Scan and store digital copies of all documents",
            "document_expiry_tracking": "Track expiry dates of certificates and documents",
            "regular_updates": "Update documents as required by scheme guidelines"
        }
        
        # Compliance checklist
        compliance_plan["compliance_checklist"] = [
            "✓ All required documents submitted",
            "✓ Information accuracy verified",
            "✓ Bank account details updated",
            "✓ Mobile number registered for SMS updates",
            "✓ Application acknowledgment received",
            "✓ Regular status monitoring setup",
            "✓ Renewal dates marked in calendar"
        ]
        
        # Record keeping requirements
        compliance_plan["record_keeping"] = {
            "mandatory_records": [
                "Application forms and receipts",
                "Approval/sanction letters",
                "Benefit payment records",
                "Renewal applications",
                "Correspondence with authorities"
            ],
            "retention_period": "Minimum 7 years as per government guidelines",
            "organization_method": "Year-wise and scheme-wise folders",
            "accessibility": "Keep originals safe, use copies for routine work"
        }
        
        return compliance_plan
    
    def _create_documentation_checklist(self, scheme_analysis: Dict) -> Dict[str, List[str]]:
        """📄 Create comprehensive documentation checklist"""
        
        checklist = {
            "universal_documents": [
                "Aadhaar Card (original + photocopy)",
                "PAN Card (if income above threshold)",
                "Bank Account Details (passbook copy)",
                "Mobile number (registered with Aadhaar)",
                "Passport size photographs (6 copies)"
            ],
            "land_related_documents": [
                "Survey Settlement Record/Revenue Record", 
                "Land Title Documents (Patta/Deed)",
                "Latest Land Classification Record",
                "Khasra/Survey Number Details",
                "Mutation Certificate (if applicable)"
            ],
            "income_and_category_documents": [
                "Income Certificate (from Tehsildar)",
                "Caste Certificate (if applicable)",
                "BPL Certificate (if applicable)",
                "Farmer Identification Number",
                "Agricultural Income Declaration"
            ],
            "crop_and_farming_documents": [
                "Crop Cultivation Certificate",
                "Seed Purchase Bills/Receipts",
                "Soil Health Card",
                "Water Source Certificate",
                "Previous Season Crop Details"
            ]
        }
        
        return checklist
    
    def _create_follow_up_schedule(self, application_guidance: Dict) -> Dict[str, List[str]]:
        """📞 Create follow-up schedule for applications"""
        
        return {
            "weekly_follow_up": [
                "Check application status online",
                "Verify document submission completeness",
                "Monitor for any additional requirements"
            ],
            "bi_weekly_follow_up": [
                "Contact concerned office if no update",
                "Verify bank account details are correct",
                "Check for any field verification requirements"
            ],
            "monthly_follow_up": [
                "Visit office if application pending beyond normal timeline",
                "File formal inquiry if necessary",
                "Seek assistance from local representatives"
            ],
            "quarterly_review": [
                "Review all active applications",
                "Plan for upcoming scheme deadlines", 
                "Update documentation as required",
                "Assess benefit realization and impact"
            ]
        }
    
    def _create_troubleshooting_guide(self) -> Dict[str, Dict[str, Any]]:
        """🔧 Create troubleshooting guide for common issues"""
        
        return {
            "application_rejection": {
                "possible_causes": [
                    "Incomplete documentation",
                    "Information mismatch in documents",
                    "Eligibility criteria not met",
                    "Late submission after deadline"
                ],
                "solutions": [
                    "Review rejection reasons carefully",
                    "Correct identified issues",
                    "Resubmit application with complete documents",
                    "Seek assistance from local agriculture office"
                ]
            },
            "delayed_benefits": {
                "possible_causes": [
                    "Verification pending",
                    "Bank account issues",
                    "Technical delays in system",
                    "Additional documentation required"
                ],
                "solutions": [
                    "Check application status regularly",
                    "Verify bank account details",
                    "Contact scheme helpline",
                    "Visit local office for status update"
                ]
            },
            "documentation_issues": {
                "possible_causes": [
                    "Documents not clear/legible",
                    "Missing required documents",
                    "Expired certificates",
                    "Name/details mismatch"
                ],
                "solutions": [
                    "Get fresh copies of unclear documents",
                    "Obtain missing certificates",
                    "Renew expired documents",
                    "Get name correction done officially"
                ]
            }
        }
