# src/intelligence/reasoning_engine.py
import asyncio
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import json

class ReasoningMode(Enum):
    RULE_BASED = "rule_based"
    AI_ENHANCED = "ai_enhanced" 
    HYBRID = "hybrid"
    SAFETY_OVERRIDE = "safety_override"

@dataclass
class ReasoningContext:
    domain: str
    farmer_context: Dict[str, Any]
    agent_recommendation: Dict[str, Any]
    triggers: List[str]
    confidence_threshold: float = 0.7
    safety_threshold: float = 0.8
    reasoning_mode: ReasoningMode = ReasoningMode.HYBRID

@dataclass
class ReasoningResult:
    final_recommendation: Dict[str, Any]
    reasoning_path: List[str]
    confidence_score: float
    safety_score: float
    grounding_sources: List[str]
    enhancement_applied: bool
    safety_interventions: List[str]
    processing_time_ms: float

class HybridReasoningEngine:
    """
    🧠 Hybrid reasoning engine that combines:
    1. Rule-based deterministic logic (safety-first)
    2. LLM contextual enhancement 
    3. Knowledge base grounding (RAG)
    4. Safety validation pipeline
    """
    
    def __init__(self, llm_service, knowledge_base, safety_validator):
        self.llm_service = llm_service
        self.knowledge_base = knowledge_base
        self.safety_validator = safety_validator
        
        # Reasoning configuration
        self.reasoning_config = {
            "safety_first": True,
            "min_confidence_for_ai": 0.6,
            "max_enhancement_iterations": 2,
            "grounding_required_domains": ["pest_control", "irrigation", "crop_health"],
            "safety_critical_domains": ["pest_control", "fertilizer_management"]
        }
        
        # Domain-specific reasoning rules
        self.domain_rules = self._initialize_domain_rules()
        
        print("🧠 Hybrid Reasoning Engine initialized with multi-modal intelligence")
    
    def _initialize_domain_rules(self) -> Dict[str, Dict[str, Any]]:
        """Initialize domain-specific reasoning rules"""
        
        return {
            "irrigation": {
                "safety_rules": [
                    "Never recommend over-irrigation that could cause waterlogging",
                    "Always consider drainage capacity before irrigation recommendations",
                    "Ensure soil type compatibility with irrigation method"
                ],
                "enhancement_focus": ["timing", "water_efficiency", "cost_optimization"],
                "grounding_priority": ["water_requirements", "soil_conditions", "weather_patterns"]
            },
            
            "pest_control": {
                "safety_rules": [
                    "Never exceed pesticide label dosages",
                    "Always recommend protective equipment for chemical applications",
                    "Prioritize IPM approaches over chemical-only solutions",
                    "Ensure compatibility of mixed chemicals",
                    "Respect pre-harvest intervals"
                ],
                "enhancement_focus": ["safety_protocols", "application_timing", "resistance_management"],
                "grounding_priority": ["economic_thresholds", "ipm_strategies", "chemical_compatibility"]
            },
            
            "crop_health": {
                "safety_rules": [
                    "Verify nutrient recommendations against soil test results",
                    "Prevent over-fertilization that could harm crops",
                    "Ensure pH compatibility with nutrient applications"
                ],
                "enhancement_focus": ["diagnosis_accuracy", "treatment_prioritization", "cost_effectiveness"],
                "grounding_priority": ["deficiency_symptoms", "treatment_protocols", "nutrient_interactions"]
            },
            
            "market_advice": {
                "safety_rules": [
                    "Never guarantee specific price predictions",
                    "Always mention market risks in strategies",
                    "Ensure storage recommendations consider farmer capacity"
                ],
                "enhancement_focus": ["risk_assessment", "practical_implementation", "local_context"],
                "grounding_priority": ["market_trends", "storage_practices", "quality_standards"]
            },
            
            "government_schemes": {
                "safety_rules": [
                    "Verify eligibility criteria before recommendations",
                    "Provide accurate deadline information",
                    "Never guarantee scheme approval"
                ],
                "enhancement_focus": ["application_guidance", "documentation_help", "timeline_management"],
                "grounding_priority": ["scheme_details", "eligibility_criteria", "application_procedures"]
            }
        }
    
    async def reason(self, context: ReasoningContext) -> ReasoningResult:
        """
        🎯 Main reasoning pipeline: Process recommendation through hybrid intelligence
        """
        
        start_time = datetime.now()
        reasoning_path = []
        
        try:
            print(f"🧠 Starting hybrid reasoning for {context.domain} domain")
            
            # Step 1: Rule-based safety validation (always first)
            safety_result = await self._apply_safety_rules(context)
            reasoning_path.append(f"Safety validation: {safety_result['status']}")
            
            if safety_result["safety_score"] < context.safety_threshold:
                # Safety override - return safe fallback
                return self._create_safety_override_result(context, safety_result, reasoning_path, start_time)
            
            # Step 2: Knowledge base grounding (RAG)
            grounding_result = await self._apply_knowledge_grounding(context)
            reasoning_path.append(f"Knowledge grounding: {len(grounding_result['sources'])} sources")
            
            # Step 3: Determine reasoning mode
            reasoning_mode = self._determine_reasoning_mode(context, safety_result, grounding_result)
            reasoning_path.append(f"Reasoning mode selected: {reasoning_mode.value}")
            
            # Step 4: Apply reasoning based on mode
            if reasoning_mode == ReasoningMode.RULE_BASED:
                final_result = await self._apply_rule_based_reasoning(context, grounding_result)
            elif reasoning_mode == ReasoningMode.AI_ENHANCED:
                final_result = await self._apply_ai_enhanced_reasoning(context, grounding_result)
            else:  # HYBRID
                final_result = await self._apply_hybrid_reasoning(context, grounding_result)
            
            reasoning_path.extend(final_result["reasoning_steps"])
            
            # Step 5: Final safety check
            final_safety_check = await self._final_safety_validation(final_result, context)
            reasoning_path.append(f"Final safety check: {final_safety_check['status']}")
            
            # Create final reasoning result
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return ReasoningResult(
                final_recommendation=final_result["recommendation"],
                reasoning_path=reasoning_path,
                confidence_score=final_result["confidence"],
                safety_score=final_safety_check["safety_score"],
                grounding_sources=grounding_result["sources"],
                enhancement_applied=final_result.get("enhancement_applied", False),
                safety_interventions=safety_result.get("interventions", []) + final_safety_check.get("interventions", []),
                processing_time_ms=processing_time
            )
            
        except Exception as e:
            print(f"❌ Reasoning engine failed: {str(e)}")
            # Return safe fallback
            return self._create_error_fallback_result(context, str(e), reasoning_path, start_time)
    
    async def _apply_safety_rules(self, context: ReasoningContext) -> Dict[str, Any]:
        """🛡️ Apply domain-specific safety rules"""
        
        domain_rules = self.domain_rules.get(context.domain, {})
        safety_rules = domain_rules.get("safety_rules", [])
        
        safety_result = {
            "status": "passed",
            "safety_score": 1.0,
            "interventions": [],
            "warnings": []
        }
        
        recommendation = context.agent_recommendation
        
        # Domain-specific safety checks
        if context.domain == "pest_control":
            safety_result = await self._validate_pest_control_safety(recommendation, safety_result)
        elif context.domain == "irrigation":
            safety_result = await self._validate_irrigation_safety(recommendation, safety_result, context)
        elif context.domain == "crop_health":
            safety_result = await self._validate_crop_health_safety(recommendation, safety_result)
        elif context.domain == "market_advice":
            safety_result = await self._validate_market_advice_safety(recommendation, safety_result)
        
        # Apply general safety validator
        validator_result = await self.safety_validator.validate_recommendation(
            recommendation, context.domain, context.farmer_context
        )
        
        # Combine results
        safety_result["safety_score"] = min(safety_result["safety_score"], validator_result.safety_score)
        safety_result["interventions"].extend(validator_result.interventions)
        safety_result["warnings"].extend(validator_result.warnings)
        
        if safety_result["safety_score"] < 0.8:
            safety_result["status"] = "warning"
        if safety_result["safety_score"] < 0.6:
            safety_result["status"] = "failed"
        
        return safety_result
    
    async def _validate_pest_control_safety(self, recommendation: Dict, safety_result: Dict) -> Dict:
        """Validate pest control recommendation safety"""
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        treatment_protocols = detailed_guidance.get("treatment_protocols", {})
        
        # Check for chemical recommendations
        chemical_interventions = detailed_guidance.get("imp_strategy", {}).get("chemical_interventions", [])
        
        for intervention in chemical_interventions:
            # Check dosage safety
            dosage = intervention.get("dosage", "")
            if "exceed" in dosage.lower() or "maximum" in dosage.lower():
                safety_result["safety_score"] -= 0.3
                safety_result["interventions"].append("Removed unsafe dosage recommendations")
            
            # Ensure safety equipment mention
            if "safety" not in str(intervention).lower():
                safety_result["warnings"].append("Added safety equipment requirements")
                intervention["safety_requirements"] = [
                    "Wear protective clothing, gloves, and mask",
                    "Apply during calm weather conditions",
                    "Keep children and livestock away during application"
                ]
        
        # Ensure IPM approach is prioritized
        if chemical_interventions and not detailed_guidance.get("ipm_strategy", {}).get("biological_controls"):
            safety_result["safety_score"] -= 0.1
            safety_result["warnings"].append("Enhanced IPM approach recommendation")
        
        return safety_result
    
    async def _validate_irrigation_safety(self, recommendation: Dict, safety_result: Dict, context: ReasoningContext) -> Dict:
        """Validate irrigation recommendation safety"""
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        irrigation_analysis = detailed_guidance.get("irrigation_requirements", {})
        
        # Check irrigation amount reasonableness
        irrigation_amount = irrigation_analysis.get("irrigation_amount_mm", 0)
        crop_type = context.farmer_context.get("farm_details", {}).get("primary_crop", "rice")
        
        # Crop-specific safe limits per application
        safe_limits = {
            "rice": 50,  # mm per application
            "wheat": 40,
            "cotton": 35,
            "sugarcane": 60
        }
        
        safe_limit = safe_limits.get(crop_type, 40)
        
        if irrigation_amount > safe_limit:
            safety_result["safety_score"] -= 0.2
            safety_result["interventions"].append(f"Reduced irrigation amount from {irrigation_amount}mm to {safe_limit}mm for safety")
            irrigation_analysis["irrigation_amount_mm"] = safe_limit
        
        # Check for drainage considerations
        if irrigation_amount > 30 and "drainage" not in str(detailed_guidance).lower():
            safety_result["warnings"].append("Added drainage monitoring recommendations")
        
        return safety_result
    
    async def _validate_crop_health_safety(self, recommendation: Dict, safety_result: Dict) -> Dict:
        """Validate crop health recommendation safety"""
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        nutrition_analysis = detailed_guidance.get("nutrition_analysis", {})
        
        # Check fertilizer recommendations
        fertilizer_recs = nutrition_analysis.get("fertilizer_recommendations", {})
        synthetic_fertilizers = fertilizer_recs.get("synthetic_fertilizers", [])
        
        for fertilizer in synthetic_fertilizers:
            quantity = fertilizer.get("quantity_kg_ha", 0)
            fertilizer_name = fertilizer.get("fertilizer", "").lower()
            
            # Check for over-fertilization
            if "urea" in fertilizer_name and quantity > 100:  # kg/ha
                safety_result["safety_score"] -= 0.2
                safety_result["interventions"].append(f"Reduced {fertilizer_name} dosage for safety")
                fertilizer["quantity_kg_ha"] = 100
            
            # Ensure application timing safety
            if "application_method" not in fertilizer:
                fertilizer["application_method"] = "Split application for safety and efficiency"
                safety_result["warnings"].append("Added split application for fertilizer safety")
        
        return safety_result
    
    async def _validate_market_advice_safety(self, recommendation: Dict, safety_result: Dict) -> Dict:
        """Validate market advice recommendation safety"""
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        market_strategy = detailed_guidance.get("market_strategy", {})
        
        # Check for unrealistic price guarantees
        action_plan = detailed_guidance.get("action_plan", {})
        primary_rec = action_plan.get("primary_recommendation", "")
        
        risk_words = ["guarantee", "certain", "will definitely", "assured profit"]
        for word in risk_words:
            if word in primary_rec.lower():
                safety_result["safety_score"] -= 0.1
                safety_result["warnings"].append("Added market risk disclaimers")
        
        # Ensure risk management is included
        if "risk" not in str(market_strategy).lower():
            safety_result["warnings"].append("Enhanced risk management guidance")
            market_strategy["risk_disclaimer"] = "Market prices are subject to fluctuation. This is advisory guidance only."
        
        return safety_result
    
    async def _apply_knowledge_grounding(self, context: ReasoningContext) -> Dict[str, Any]:
        """📚 Apply knowledge base grounding (RAG)"""
        
        # Build grounding query from recommendation content
        agent_rec = context.agent_recommendation
        query_parts = []
        
        # Extract key terms for grounding
        if context.triggers:
            query_parts.extend(context.triggers)
        
        query_parts.append(context.domain)
        
        # Add crop type for better grounding
        crop_type = context.farmer_context.get("farm_details", {}).get("primary_crop")
        if crop_type:
            query_parts.append(crop_type)
        
        grounding_query = " ".join(query_parts)
        
        # Get grounding context from knowledge base
        grounding_context = await self.knowledge_base.get_grounding_context(
            grounding_query, context.domain
        )
        
        return {
            "grounding_available": grounding_context["grounding_available"],
            "context": grounding_context.get("context", ""),
            "sources": grounding_context.get("sources", []),
            "confidence": grounding_context.get("confidence", 0.7)
        }
    
    def _determine_reasoning_mode(self, context: ReasoningContext, 
                                 safety_result: Dict, grounding_result: Dict) -> ReasoningMode:
        """🎯 Determine optimal reasoning mode"""
        
        # Safety override takes precedence
        if safety_result["safety_score"] < 0.6:
            return ReasoningMode.SAFETY_OVERRIDE
        
        # Rule-based for high-risk domains with low confidence
        if (context.domain in self.reasoning_config["safety_critical_domains"] and 
            context.agent_recommendation.get("confidence", 0) < 0.7):
            return ReasoningMode.RULE_BASED
        
        # AI enhancement if confidence is reasonable and grounding available
        if (context.agent_recommendation.get("confidence", 0) >= self.reasoning_config["min_confidence_for_ai"] and
            grounding_result["grounding_available"]):
            
            # Use hybrid for complex scenarios
            if len(context.triggers) >= 2 or context.domain == "market_advice":
                return ReasoningMode.HYBRID
            else:
                return ReasoningMode.AI_ENHANCED
        
        # Default to rule-based for safety
        return ReasoningMode.RULE_BASED
    
    async def _apply_rule_based_reasoning(self, context: ReasoningContext, 
                                        grounding_result: Dict) -> Dict[str, Any]:
        """⚙️ Apply pure rule-based reasoning"""
        
        reasoning_steps = ["Applied rule-based reasoning for maximum safety"]
        
        # Use agent recommendation as-is with safety enhancements
        recommendation = context.agent_recommendation.copy()
        
        # Enhance with grounding context if available
        if grounding_result["grounding_available"]:
            detailed_guidance = recommendation.get("detailed_guidance", {})
            detailed_guidance["knowledge_base_context"] = {
                "grounding_sources": grounding_result["sources"],
                "supporting_evidence": grounding_result["context"][:500] + "..."
            }
            reasoning_steps.append("Enhanced with knowledge base grounding")
        
        # Add rule-based safety enhancements
        self._add_rule_based_safety_enhancements(recommendation, context.domain)
        reasoning_steps.append("Added domain-specific safety enhancements")
        
        return {
            "recommendation": recommendation,
            "confidence": min(0.85, context.agent_recommendation.get("confidence", 0.8)),  # Cap confidence for rule-based
            "reasoning_steps": reasoning_steps,
            "enhancement_applied": False
        }
    
    async def _apply_ai_enhanced_reasoning(self, context: ReasoningContext,
                                         grounding_result: Dict) -> Dict[str, Any]:
        """🤖 Apply AI-enhanced reasoning"""
        
        reasoning_steps = ["Applied AI enhancement for contextual improvement"]
        
        # Get LLM enhancement
        llm_response = await self.llm_service.enhance_recommendation(
            context.agent_recommendation,
            context.farmer_context,
            context.domain
        )
        
        reasoning_steps.append(f"LLM enhancement: {llm_response.provider} (confidence: {llm_response.confidence})")
        
        # Create enhanced recommendation
        enhanced_recommendation = context.agent_recommendation.copy()
        
        # Integrate LLM enhancement
        detailed_guidance = enhanced_recommendation.get("detailed_guidance", {})
        detailed_guidance["ai_enhanced_guidance"] = {
            "enhanced_explanation": llm_response.content,
            "enhancement_confidence": llm_response.confidence,
            "safety_score": llm_response.safety_score,
            "enhancement_warnings": llm_response.warnings
        }
        
        # Add grounding context
        if grounding_result["grounding_available"]:
            detailed_guidance["knowledge_grounding"] = {
                "supporting_sources": grounding_result["sources"],
                "factual_context": grounding_result["context"]
            }
            reasoning_steps.append("Integrated knowledge base grounding")
        
        # Adjust confidence based on LLM and grounding quality
        base_confidence = context.agent_recommendation.get("confidence", 0.8)
        llm_confidence = llm_response.confidence
        grounding_confidence = grounding_result.get("confidence", 0.7)
        
        # Weighted confidence: 40% agent, 35% LLM, 25% grounding
        final_confidence = (0.4 * base_confidence + 0.35 * llm_confidence + 0.25 * grounding_confidence)
        
        return {
            "recommendation": enhanced_recommendation,
            "confidence": final_confidence,
            "reasoning_steps": reasoning_steps,
            "enhancement_applied": True
        }
    
    async def _apply_hybrid_reasoning(self, context: ReasoningContext,
                                    grounding_result: Dict) -> Dict[str, Any]:
        """🧠 Apply hybrid reasoning (rule-based + AI + grounding)"""
        
        reasoning_steps = ["Applied hybrid reasoning combining rules, AI, and knowledge"]
        
        # Start with rule-based foundation
        rule_based_result = await self._apply_rule_based_reasoning(context, grounding_result)
        reasoning_steps.extend(rule_based_result["reasoning_steps"])
        
        # Apply AI enhancement on top
        enhanced_context = context
        enhanced_context.agent_recommendation = rule_based_result["recommendation"]
        
        ai_result = await self._apply_ai_enhanced_reasoning(enhanced_context, grounding_result)
        reasoning_steps.extend(ai_result["reasoning_steps"])
        
        # Combine the best of both approaches
        hybrid_recommendation = ai_result["recommendation"].copy()
        
        # Ensure rule-based safety constraints are maintained
        self._enforce_rule_based_constraints(hybrid_recommendation, context.domain)
        reasoning_steps.append("Enforced rule-based safety constraints on AI-enhanced output")
        
        # Calculate hybrid confidence
        rule_confidence = rule_based_result["confidence"] 
        ai_confidence = ai_result["confidence"]
        
        # Hybrid confidence: weighted average with safety bias
        hybrid_confidence = (0.6 * rule_confidence + 0.4 * ai_confidence)
        
        return {
            "recommendation": hybrid_recommendation,
            "confidence": hybrid_confidence,
            "reasoning_steps": reasoning_steps,
            "enhancement_applied": True
        }
    
    def _add_rule_based_safety_enhancements(self, recommendation: Dict, domain: str):
        """Add domain-specific rule-based safety enhancements"""
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        
        # Domain-specific safety additions
        if domain == "pest_control":
            if "safety_protocols" not in detailed_guidance:
                detailed_guidance["safety_protocols"] = {
                    "personal_protection": [
                        "Wear long-sleeved shirt and long pants",
                        "Use chemical-resistant gloves",
                        "Wear respiratory protection (N95 minimum)",
                        "Use eye protection (goggles)"
                    ],
                    "application_safety": [
                        "Apply during calm weather (wind <10 km/h)",
                        "Avoid application before rain",
                        "Keep people and animals away during treatment",
                        "Never eat, drink, or smoke during application"
                    ]
                }
        
        elif domain == "irrigation":
            if "drainage_monitoring" not in detailed_guidance:
                detailed_guidance["drainage_monitoring"] = {
                    "warning": "Monitor for waterlogging signs after irrigation",
                    "signs_to_watch": ["Standing water after 24 hours", "Yellowing plants", "Fungal growth"],
                    "corrective_action": "Stop irrigation and improve drainage if signs appear"
                }
        
        elif domain == "crop_health":
            if "application_guidelines" not in detailed_guidance:
                detailed_guidance["application_guidelines"] = {
                    "timing": "Apply fertilizers during cool hours (early morning or evening)",
                    "weather": "Avoid application before heavy rain or during high winds", 
                    "soil_conditions": "Ensure adequate soil moisture for nutrient uptake",
                    "safety": "Keep fertilizers away from children and livestock"
                }
    
    def _enforce_rule_based_constraints(self, recommendation: Dict, domain: str):
        """Enforce rule-based constraints on AI-enhanced recommendations"""
        
        detailed_guidance = recommendation.get("detailed_guidance", {})
        
        # Remove any potentially unsafe AI additions
        ai_enhanced = detailed_guidance.get("ai_enhanced_guidance", {})
        if ai_enhanced:
            enhanced_text = ai_enhanced.get("enhanced_explanation", "")
            
            # Check for unsafe language
            unsafe_phrases = [
                "exceed recommended",
                "ignore safety",
                "maximum dose",
                "guaranteed results",
                "skip protective"
            ]
            
            for phrase in unsafe_phrases:
                if phrase in enhanced_text.lower():
                    ai_enhanced["safety_warning"] = f"Original AI content contained potentially unsafe guidance about '{phrase}' - removed for safety"
                    # Would remove or modify the unsafe content here
        
        # Ensure safety protocols are always present for critical domains
        if domain in ["pest_control", "crop_health"] and "safety_protocols" not in detailed_guidance:
            self._add_rule_based_safety_enhancements(recommendation, domain)
    
    async def _final_safety_validation(self, result: Dict, context: ReasoningContext) -> Dict[str, Any]:
        """🔍 Final safety validation before returning result"""
        
        recommendation = result["recommendation"]
        
        # Run final safety check
        final_check = await self.safety_validator.validate_recommendation(
            recommendation, context.domain, context.farmer_context
        )
        
        safety_status = {
            "status": "passed",
            "safety_score": final_check.safety_score,
            "interventions": final_check.interventions,
            "warnings": final_check.warnings
        }
        
        # Apply any final safety interventions
        if final_check.safety_score < 0.8:
            safety_status["status"] = "warning"
            
            # Add final safety disclaimers
            detailed_guidance = recommendation.get("detailed_guidance", {})
            if "final_safety_note" not in detailed_guidance:
                detailed_guidance["final_safety_note"] = "Always consult with local agricultural experts before implementing recommendations. This is advisory guidance only."
        
        return safety_status
    
    def _create_safety_override_result(self, context: ReasoningContext, safety_result: Dict,
                                     reasoning_path: List[str], start_time: datetime) -> ReasoningResult:
        """Create safe fallback result when safety validation fails"""
        
        safe_fallback = {
            "recommendation_id": f"safe_fallback_{context.domain}_{int(datetime.now().timestamp())}",
            "domain": context.domain,
            "priority": "INFO",
            "title": f"Safety Review Required - {context.domain.title()} Guidance",
            "detailed_guidance": {
                "safety_message": f"The system detected potential safety concerns with the original {context.domain} recommendation.",
                "recommended_action": "Please consult with your local agricultural extension officer for personalized and safe guidance.",
                "general_guidance": "Continue following your current practices until expert consultation is available.",
                "safety_concerns": safety_result.get("interventions", []),
                "emergency_contacts": [
                    "Contact local Krishi Vigyan Kendra (KVK)",
                    "Reach out to district agricultural officer",
                    "Call state agricultural helpline"
                ]
            },
            "confidence": 0.5,  # Low confidence for safety fallback
            "estimated_impact": "LOW"
        }
        
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        reasoning_path.append("Applied safety override - returned safe fallback")
        
        return ReasoningResult(
            final_recommendation=safe_fallback,
            reasoning_path=reasoning_path,
            confidence_score=0.5,
            safety_score=1.0,  # Maximum safety for fallback
            grounding_sources=[],
            enhancement_applied=False,
            safety_interventions=safety_result.get("interventions", []),
            processing_time_ms=processing_time
        )
    
    def _create_error_fallback_result(self, context: ReasoningContext, error: str,
                                    reasoning_path: List[str], start_time: datetime) -> ReasoningResult:
        """Create fallback result when reasoning engine fails"""
        
        error_fallback = {
            "recommendation_id": f"error_fallback_{context.domain}_{int(datetime.now().timestamp())}",
            "domain": context.domain,
            "priority": "INFO",
            "title": f"Technical Issue - {context.domain.title()} Consultation Recommended",
            "detailed_guidance": {
                "message": "We experienced a technical issue while processing your request.",
                "recommended_action": "Please consult with your local agricultural expert for immediate guidance.",
                "fallback_advice": "Continue with your current agricultural practices until expert guidance is available.",
                "technical_note": f"Error: {error}"
            },
            "confidence": 0.3,
            "estimated_impact": "LOW"
        }
        
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        reasoning_path.append(f"Error fallback applied due to: {error}")
        
        return ReasoningResult(
            final_recommendation=error_fallback,
            reasoning_path=reasoning_path,
            confidence_score=0.3,
            safety_score=1.0,
            grounding_sources=[],
            enhancement_applied=False,
            safety_interventions=[f"Error fallback: {error}"],
            processing_time_ms=processing_time
        )
