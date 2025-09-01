# src/intelligence/llm_service.py
import os
import asyncio
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass
from datetime import datetime
import json

class LLMProvider(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    MOCK = "mock"

@dataclass
class LLMRequest:
    prompt: str
    context: Dict[str, Any]
    max_tokens: int = 1000
    temperature: float = 0.3
    system_prompt: str = ""
    safety_filters: List[str] = None

@dataclass
class LLMResponse:
    content: str
    provider: str
    confidence: float
    safety_score: float
    token_usage: Dict[str, int]
    processing_time_ms: float
    warnings: List[str]

class LLMService:
    """
    🧠 Multi-provider LLM service with safety-first design
    Supports OpenAI, Anthropic, and mock mode for development
    """
    
    def __init__(self):
        self.use_mock_data = os.getenv("USE_MOCK_DATA", "true").lower() == "true"
        self.primary_provider = LLMProvider.OPENAI
        self.fallback_provider = LLMProvider.ANTHROPIC
        
        # Agriculture-specific system prompts
        self.system_prompts = {
            "agricultural_advisor": """You are an expert agricultural advisor with deep knowledge of farming practices, crop management, and sustainable agriculture. 

CRITICAL SAFETY RULES:
- NEVER recommend pesticide dosages above label recommendations
- NEVER suggest mixing incompatible chemicals
- ALWAYS emphasize safety equipment for chemical applications
- NEVER recommend actions that could harm crops, soil, or farmers
- If uncertain about any recommendation, state "consult local agricultural expert"

Your responses should be:
- Practical and implementable by farmers
- Based on scientific agricultural principles
- Culturally sensitive to Indian farming practices
- Clear and actionable
- Cost-conscious for small farmers""",

            "crop_health_specialist": """You are a crop health and plant pathology specialist. Provide evidence-based recommendations for crop diseases, nutrient deficiencies, and plant health management.

SAFETY PRIORITIES:
- Recommend IPM (Integrated Pest Management) approaches first
- Suggest biological and cultural controls before chemical interventions
- Ensure recommended treatments are appropriate for the crop stage
- Consider environmental impact and farmer safety""",

            "market_advisor": """You are an agricultural market analyst and financial advisor specializing in helping farmers maximize their income through better market timing, quality improvement, and value addition.

FOCUS AREAS:
- Price trend analysis and market timing
- Quality improvement for premium pricing
- Post-harvest management
- Direct marketing opportunities
- Risk management strategies"""
        }
        
        self._initialize_providers()
        print(f"🧠 LLMService initialized - Mode: {'Mock' if self.use_mock_data else 'Production'}")
    
    def _initialize_providers(self):
        """Initialize LLM provider connections"""
        
        if not self.use_mock_data:
            try:
                # Initialize OpenAI
                self.openai_key = os.getenv("OPENAI_API_KEY")
                if self.openai_key:
                    import openai
                    self.openai_client = openai.AsyncOpenAI(api_key=self.openai_key)
                    print("✅ OpenAI client initialized")
                
                # Initialize Anthropic
                self.anthropic_key = os.getenv("ANTHROPIC_API_KEY")
                if self.anthropic_key:
                    import anthropic
                    self.anthropic_client = anthropic.AsyncAnthropic(api_key=self.anthropic_key)
                    print("✅ Anthropic client initialized")
                    
            except ImportError as e:
                print(f"⚠️  LLM library not installed: {e}")
                self.use_mock_data = True
        
        if self.use_mock_data:
            print("🎭 Using mock LLM responses for development")
    
    async def enhance_recommendation(self, agent_recommendation: Dict[str, Any], 
                                   farmer_context: Dict[str, Any],
                                   domain: str) -> LLMResponse:
        """
        🎯 Main method: Enhance agent recommendation with contextual AI intelligence
        """
        
        start_time = datetime.now()
        
        try:
            # Build contextual prompt
            llm_request = self._build_enhancement_request(
                agent_recommendation, farmer_context, domain
            )
            
            # Get LLM response
            if self.use_mock_data:
                response = await self._get_mock_response(llm_request, domain)
            else:
                response = await self._get_production_response(llm_request)
            
            # Validate and enhance response
            enhanced_response = await self._validate_and_enhance_response(
                response, agent_recommendation, domain
            )
            
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return LLMResponse(
                content=enhanced_response["content"],
                provider=enhanced_response["provider"],
                confidence=enhanced_response["confidence"],
                safety_score=enhanced_response["safety_score"],
                token_usage=enhanced_response.get("token_usage", {"prompt": 0, "completion": 0}),
                processing_time_ms=processing_time,
                warnings=enhanced_response.get("warnings", [])
            )
            
        except Exception as e:
            print(f"❌ LLM enhancement failed: {str(e)}")
            # Return fallback response
            return LLMResponse(
                content=self._generate_fallback_response(agent_recommendation),
                provider="fallback",
                confidence=0.6,
                safety_score=1.0,
                token_usage={"prompt": 0, "completion": 0},
                processing_time_ms=(datetime.now() - start_time).total_seconds() * 1000,
                warnings=[f"LLM enhancement failed: {str(e)}"]
            )
    
    def _build_enhancement_request(self, agent_rec: Dict, farmer_context: Dict, domain: str) -> LLMRequest:
        """🔧 Build contextual prompt for LLM enhancement"""
        
        # Extract key information
        farmer_name = farmer_context.get("name", "Farmer")
        farmer_lang = farmer_context.get("preferences", {}).get("language", "english")
        crop_type = farmer_context.get("farm_details", {}).get("primary_crop", "rice") 
        farm_size = farmer_context.get("farm_details", {}).get("total_land_ha", 1.0)
        location = farmer_context.get("location", {})
        
        # Build contextual prompt
        context_prompt = f"""
FARMER CONTEXT:
- Name: {farmer_name}
- Primary Crop: {crop_type}
- Farm Size: {farm_size} hectares
- Location: {location.get('district', 'Unknown')}, {location.get('state', 'India')}
- Preferred Language: {farmer_lang}
- Experience Level: {farmer_context.get('farm_details', {}).get('farming_experience_years', 10)} years

AGENT RECOMMENDATION:
Domain: {domain}
Primary Action: {agent_rec.get('title', agent_rec.get('primary_action', 'No action specified'))}
Confidence: {agent_rec.get('confidence', 0.8)}

DETAILED GUIDANCE PROVIDED BY AGENT:
{json.dumps(agent_rec.get('detailed_guidance', {}), indent=2)}

ENHANCEMENT REQUEST:
Please enhance this agricultural recommendation by:

1. CONTEXTUALIZING: Adapt the technical advice for this specific farmer's situation
2. CLARIFYING: Explain complex terms in simple, practical language
3. LOCALIZING: Consider local conditions, practices, and cultural context
4. PRIORITIZING: Highlight the most critical actions the farmer should take immediately
5. MOTIVATING: Explain WHY this recommendation will benefit the farmer specifically

IMPORTANT REQUIREMENTS:
- Keep response practical and implementable
- Use simple language appropriate for {farmer_lang} speakers
- Include specific timelines and steps
- Mention cost considerations for small farmers
- Always emphasize safety where applicable
- If recommending chemicals, stress proper safety equipment

Provide an enhanced, farmer-friendly version of this recommendation that builds upon the agent's technical analysis while making it more accessible and actionable for {farmer_name}.
"""

        system_prompt_key = {
            "irrigation": "agricultural_advisor",
            "pest_control": "crop_health_specialist", 
            "crop_health": "crop_health_specialist",
            "market_advice": "market_advisor",
            "government_schemes": "agricultural_advisor"
        }.get(domain, "agricultural_advisor")
        
        return LLMRequest(
            prompt=context_prompt.strip(),
            context=farmer_context,
            max_tokens=1200,
            temperature=0.3,  # Conservative for agricultural advice
            system_prompt=self.system_prompts[system_prompt_key],
            safety_filters=["agriculture_safety", "chemical_safety", "financial_safety"]
        )
    
    async def _get_production_response(self, request: LLMRequest) -> Dict[str, Any]:
        """🔥 Get response from production LLM providers"""
        
        # Try primary provider first
        try:
            if self.primary_provider == LLMProvider.OPENAI and hasattr(self, 'openai_client'):
                return await self._call_openai(request)
        except Exception as e:
            print(f"⚠️  Primary provider failed: {e}")
        
        # Try fallback provider
        try:
            if self.fallback_provider == LLMProvider.ANTHROPIC and hasattr(self, 'anthropic_client'):
                return await self._call_anthropic(request)
        except Exception as e:
            print(f"⚠️  Fallback provider failed: {e}")
        
        raise Exception("All LLM providers failed")
    
    async def _call_openai(self, request: LLMRequest) -> Dict[str, Any]:
        """Call OpenAI GPT-4 API"""
        
        messages = [
            {"role": "system", "content": request.system_prompt},
            {"role": "user", "content": request.prompt}
        ]
        
        response = await self.openai_client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=messages,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            presence_penalty=0.1,
            frequency_penalty=0.1
        )
        
        return {
            "content": response.choices[0].message.content,
            "provider": "openai",
            "confidence": 0.85,
            "safety_score": 0.95,  # High safety score for GPT-4
            "token_usage": {
                "prompt": response.usage.prompt_tokens,
                "completion": response.usage.completion_tokens
            }
        }
    
    async def _call_anthropic(self, request: LLMRequest) -> Dict[str, Any]:
        """Call Anthropic Claude API"""
        
        response = await self.anthropic_client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=request.max_tokens,
            system=request.system_prompt,
            messages=[
                {"role": "user", "content": request.prompt}
            ],
            temperature=request.temperature
        )
        
        return {
            "content": response.content[0].text,
            "provider": "anthropic", 
            "confidence": 0.87,
            "safety_score": 0.97,  # High safety score for Claude
            "token_usage": {
                "prompt": response.usage.input_tokens,
                "completion": response.usage.output_tokens
            }
        }
    
    async def _get_mock_response(self, request: LLMRequest, domain: str) -> Dict[str, Any]:
        """🎭 Generate realistic mock responses for development"""
        
        # Simulate processing delay
        await asyncio.sleep(0.5)
        
        mock_responses = {
            "irrigation": {
                "content": """🌾 **Enhanced Irrigation Guidance for {farmer_name}**

Based on your current soil moisture levels and weather conditions, here's what you need to do:

**🚨 IMMEDIATE ACTION (Next 2 hours):**
- Apply 25mm of water to your {crop_type} field immediately
- Check your drip irrigation system for any blockages before starting
- Monitor soil moisture at 30cm depth after 24 hours

**💡 WHY THIS MATTERS FOR YOU:**
Your 2.5-hectare field is showing stress signs, and with no rain expected for the next week, immediate irrigation will prevent:
- 15-20% yield loss due to water stress during critical flowering stage
- Poor grain filling which reduces quality and market price
- Potential savings of ₹8,000-₹12,000 in lost income

**⏰ OPTIMAL TIMING:**
- Start irrigation at 5:30 AM tomorrow for maximum efficiency
- Avoid midday irrigation (11 AM - 3 PM) to prevent evaporation losses
- Complete irrigation by 8 AM for best water absorption

**💰 COST ANALYSIS:**
- Water cost: ₹800 for this irrigation cycle
- Electricity: ₹300 for 4 hours of pump operation
- **Potential income protected: ₹10,000+**

**🔍 MONITORING:**
Check soil moisture daily and plan next irrigation in 5-7 days based on weather forecast.""",
                "confidence": 0.91,
                "safety_score": 0.98
            },
            
            "pest_control": {
                "content": """🐛 **Smart Pest Management Plan for {farmer_name}**

Your field is showing early signs of pest pressure. Here's your step-by-step action plan:

**🚨 IMMEDIATE ACTIONS (Today):**
1. **Scout Your Field**: Walk through and count pests on 10 random plants
2. **Set Up Traps**: Install 5 pheromone traps around field borders
3. **Release Beneficials**: Purchase and release ladybird beetles (₹500 investment)

**🛡️ INTEGRATED APPROACH (IPM):**
- **Week 1**: Biological control with beneficial insects
- **Week 2**: Cultural practices - remove weeds and crop residues  
- **Week 3**: Targeted chemical spray ONLY if pest levels exceed 15 per plant

**⚠️ SAFETY FIRST (If chemicals needed):**
- Wear full protective equipment: mask, gloves, long sleeves
- Apply early morning (6-8 AM) when beneficial insects are less active
- Never exceed label dosage - more is NOT better
- Keep children and livestock away during application

**💰 ECONOMIC SMART APPROACH:**
- Biological control cost: ₹800 per hectare
- Chemical control cost: ₹1,200 per hectare
- **Potential yield protection: 10-15% (₹15,000 value)**

**📊 SUCCESS INDICATORS:**
- Pest count below 10 per plant within 2 weeks
- Beneficial insects visible in field
- No new damage on younger leaves""",
                "confidence": 0.88,
                "safety_score": 0.95
            },
            
            "crop_health": {
                "content": """🌱 **Comprehensive Crop Health Recovery Plan for {farmer_name}**

Your {crop_type} crop is showing nutrient deficiency symptoms. Here's your recovery strategy:

**🚨 URGENT INTERVENTION (Next 24 hours):**
- Apply foliar spray of micronutrients (Zinc + Boron solution)
- Mix: 5g Zinc Sulfate + 1g Borax in 1 liter water
- Spray early morning on both leaf surfaces

**📋 COMPLETE NUTRITION PROGRAM:**

**Week 1-2: Emergency Recovery**
- Foliar nutrition every 3 days
- Soil application of balanced NPK (19:19:19) @ 25kg/hectare
- Ensure adequate soil moisture for nutrient uptake

**Week 3-4: Growth Boost**
- Organic matter addition: 500kg compost per hectare
- Potassium boost for flower/fruit development
- Monitor plant response and leaf color improvement

**💡 UNDERSTANDING THE PROBLEM:**
- Yellowing indicates nitrogen deficiency affecting photosynthesis
- Poor flowering suggests phosphorus and boron shortage
- This typically happens during rapid growth phases

**💰 INVESTMENT & RETURNS:**
- Total nutrition cost: ₹3,500 per hectare
- Expected yield improvement: 20-25%
- **Additional income potential: ₹18,000-₹25,000**

**📈 SUCCESS TRACKING:**
- New leaves should show green color within 10 days
- Increased flowering within 2 weeks
- Overall plant vigor improvement in 3 weeks""",
                "confidence": 0.86,
                "safety_score": 0.96
            },
            
            "market_advice": {
                "content": """💰 **Strategic Market Plan for {farmer_name}**

Market conditions are favorable for strategic positioning. Here's your profit maximization plan:

**📊 CURRENT MARKET ANALYSIS:**
- {crop_type} prices trending upward (+8% in last 2 weeks)
- Quality premium available: 15-20% above base price
- Festival demand approaching in 6 weeks

**🎯 RECOMMENDED STRATEGY: "Quality + Timing"**

**Phase 1: Quality Enhancement (Next 2 weeks)**
- Focus on grade improvement through careful harvesting
- Proper drying to achieve 14% moisture content
- Clean sorting to remove damaged grains

**Phase 2: Strategic Timing (Weeks 3-4)**
- Hold 60% of produce for 3-4 weeks (festival demand)
- Sell 40% immediately for cash flow
- Monitor daily prices through SMS alerts

**💡 PROFIT OPTIMIZATION TACTICS:**
1. **Direct Marketing**: Sell to local mills (₹200/quintal premium)
2. **Quality Certification**: Get produce tested for grade certification
3. **Bulk Buyers**: Contact 3-4 buyers for competitive quotes

**📈 FINANCIAL PROJECTIONS:**
- Immediate sale (40%): Current market rate ₹2,200/quintal
- Strategic holding (60%): Expected ₹2,500/quintal
- **Additional profit potential: ₹8,000-₹12,000 for your 2.5 ha**

**⚠️ RISK MANAGEMENT:**
- Set stop-loss at ₹2,100/quintal to limit downside
- Ensure proper storage to prevent quality deterioration
- Keep emergency cash aside for 1 month expenses""",
                "confidence": 0.83,
                "safety_score": 0.92
            },
            
            "government_schemes": {
                "content": """🏛️ **Government Benefits Action Plan for {farmer_name}**

You're eligible for multiple schemes worth ₹25,000+ annually. Here's your application roadmap:

**🚨 PRIORITY APPLICATIONS (This Month):**

**1. PM-KISAN (₹6,000/year)** - URGENT
- Status: Eligible immediately
- Required: Aadhaar + Land documents + Bank account
- Application: Online at pmkisan.gov.in
- Timeline: Money in 60 days

**2. Crop Insurance (PMFBY)** - HIGH PRIORITY  
- Coverage: Up to ₹50,000 for weather/pest losses
- Premium: Only ₹750 (Government pays ₹6,750)
- Application: Through your bank or online
- Deadline: Within 2 weeks of sowing

**📋 COMPLETE DOCUMENTATION CHECKLIST:**
✓ Aadhaar Card (original + 3 copies)
✓ Land documents (Patta/Title deed)
✓ Bank passbook (with IFSC code)
✓ Passport photos (6 copies)
✓ Mobile number (Aadhaar-linked)

**💡 APPLICATION STRATEGY:**
- Visit Common Service Center (CSC) in your village
- Take all documents in one visit to avoid multiple trips
- Get acknowledgment receipts for tracking
- Note down application numbers for follow-up

**📞 FOLLOW-UP PLAN:**
- Week 1: Submit applications
- Week 3: Check status online
- Week 6: Contact office if no response
- Monthly: Monitor benefit payments

**💰 TOTAL EXPECTED BENEFITS:**
- PM-KISAN: ₹6,000/year
- State scheme eligibility: ₹8,000/year  
- Insurance coverage: ₹50,000 protection
- **Total value: ₹64,000+ protection & income**""",
                "confidence": 0.90,
                "safety_score": 0.99
            }
        }
        
        mock_data = mock_responses.get(domain, mock_responses["irrigation"])
        
        # Personalize the mock response
        farmer_name = request.context.get("name", "Farmer")
        crop_type = request.context.get("farm_details", {}).get("primary_crop", "rice")
        
        content = mock_data["content"].format(
            farmer_name=farmer_name,
            crop_type=crop_type
        )
        
        return {
            "content": content,
            "provider": "mock_llm",
            "confidence": mock_data["confidence"],
            "safety_score": mock_data["safety_score"],
            "token_usage": {"prompt": 250, "completion": 800}
        }
    
    async def _validate_and_enhance_response(self, response: Dict, 
                                           agent_rec: Dict, domain: str) -> Dict[str, Any]:
        """🛡️ Validate LLM response for safety and quality"""
        
        content = response["content"]
        warnings = []
        
        # Safety validation
        safety_score = response.get("safety_score", 0.8)
        
        # Check for unsafe recommendations
        unsafe_keywords = [
            "exceed dosage", "mix all chemicals", "ignore safety", 
            "maximum pesticide", "skip protective gear"
        ]
        
        for keyword in unsafe_keywords:
            if keyword.lower() in content.lower():
                safety_score -= 0.2
                warnings.append(f"Potentially unsafe advice detected: {keyword}")
        
        # Enhance with safety reminders for specific domains
        if domain == "pest_control" and "chemical" in content.lower():
            if "safety" not in content.lower():
                content += "\n\n⚠️ **SAFETY REMINDER**: Always wear protective equipment when handling any chemicals."
                warnings.append("Added safety reminder for chemical usage")
        
        # Ensure practical implementation guidance
        if "₹" not in content and domain in ["irrigation", "crop_health", "market_advice"]:
            warnings.append("Cost information missing - farmer decision-making may be impacted")
        
        # Confidence adjustment based on validation
        confidence = response.get("confidence", 0.8)
        if warnings:
            confidence -= len(warnings) * 0.05
        
        return {
            "content": content,
            "provider": response["provider"],
            "confidence": max(0.3, confidence),
            "safety_score": max(0.5, safety_score),
            "token_usage": response.get("token_usage", {}),
            "warnings": warnings
        }
    
    def _generate_fallback_response(self, agent_rec: Dict) -> str:
        """Generate fallback response when LLM fails"""
        
        primary_action = agent_rec.get("title", agent_rec.get("primary_action", "Follow the recommended action"))
        
        return f"""**Agricultural Recommendation**

{primary_action}

**Implementation Guidance:**
Please follow the detailed technical guidance provided by our agricultural experts. If you need clarification on any technical aspects, consult with your local agricultural extension officer.

**Important:** This recommendation is based on current field conditions and scientific agricultural practices. Always prioritize safety when implementing any farming interventions.

For personalized guidance, contact your nearest Krishi Vigyan Kendra (KVK) or agricultural extension office."""

    async def generate_conversational_response(self, user_question: str, 
                                             context: Dict[str, Any]) -> LLMResponse:
        """
        💬 Generate conversational responses for farmer queries
        """
        
        conversational_prompt = f"""
FARMER QUESTION: {user_question}

FARMER CONTEXT:
{json.dumps(context, indent=2)}

Please provide a helpful, conversational response to the farmer's question. Keep your response:
- Practical and actionable
- Appropriate for their experience level
- Culturally sensitive to Indian farming practices
- Cost-conscious for small farmers
- Safety-focused when applicable

If the question is outside agricultural topics, politely redirect to farming-related assistance.
"""

        request = LLMRequest(
            prompt=conversational_prompt,
            context=context,
            max_tokens=800,
            temperature=0.4,
            system_prompt=self.system_prompts["agricultural_advisor"]
        )
        
        if self.use_mock_data:
            mock_response = f"""Thank you for your question about {user_question}.

Based on your farming context, here's my advice:

This is a common concern among farmers in your region. The best approach would be to:

1. **Immediate steps**: Address the most urgent aspects first
2. **Medium-term planning**: Implement systematic improvements  
3. **Long-term strategy**: Build sustainable farming practices

For your specific situation with {context.get('farm_details', {}).get('primary_crop', 'your crop')}, I recommend consulting with your local agricultural extension officer for personalized guidance.

Would you like more specific information about any particular aspect of this recommendation?"""
            
            return LLMResponse(
                content=mock_response,
                provider="mock_conversational",
                confidence=0.75,
                safety_score=0.95,
                token_usage={"prompt": 150, "completion": 200},
                processing_time_ms=500,
                warnings=[]
            )
        else:
            return await self.enhance_recommendation({}, context, "conversational")
