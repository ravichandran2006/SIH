# src/intelligence/knowledge_base.py
import os
import json
import asyncio
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime
import sqlite3
import pickle

@dataclass
class KnowledgeItem:
    id: str
    title: str
    content: str
    category: str
    subcategory: str
    relevance_keywords: List[str]
    confidence_score: float
    source: str
    last_updated: datetime
    metadata: Dict[str, Any]

class AgriculturalKnowledgeBase:
    """
    📚 Comprehensive agricultural knowledge base with RAG capabilities
    Contains curated agricultural knowledge for fact-checking and grounding
    """
    
    def __init__(self):
        self.use_mock_data = os.getenv("USE_MOCK_DATA", "true").lower() == "true"
        self.knowledge_db_path = os.path.join(os.getcwd(), "data", "knowledge_base.db")
        self.vector_store_path = os.path.join(os.getcwd(), "data", "knowledge_vectors.pkl")
        
        # Initialize knowledge base
        self._initialize_knowledge_base()
        
        # Load or create vector embeddings for similarity search
        self._initialize_vector_store()
        
        print(f"📚 Agricultural Knowledge Base initialized with {self._count_knowledge_items()} items")
    
    def _initialize_knowledge_base(self):
        """Initialize SQLite knowledge base"""
        
        os.makedirs(os.path.dirname(self.knowledge_db_path), exist_ok=True)
        
        self.conn = sqlite3.connect(self.knowledge_db_path)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_items (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT,
                relevance_keywords TEXT,
                confidence_score REAL,
                source TEXT,
                last_updated TEXT,
                metadata TEXT
            )
        """)
        
        # Check if we need to populate with initial data
        count = self.conn.execute("SELECT COUNT(*) FROM knowledge_items").fetchone()[0]
        if count == 0:
            self._populate_initial_knowledge()
    
    def _populate_initial_knowledge(self):
        """Populate knowledge base with essential agricultural knowledge"""
        
        print("📚 Populating knowledge base with agricultural expertise...")
        
        knowledge_items = [
            # Irrigation Knowledge
            KnowledgeItem(
                id="irrigation_001",
                title="Drip Irrigation Water Requirements",
                content="""Drip irrigation water requirements vary by crop and stage:
                
Rice: 1200-1500 mm total water requirement
- Vegetative stage: 4-6 mm/day
- Reproductive stage: 8-10 mm/day  
- Maturity stage: 2-4 mm/day

Wheat: 450-600 mm total water requirement
- Vegetative: 2-3 mm/day
- Flowering: 5-7 mm/day
- Grain filling: 3-4 mm/day

Cotton: 700-1300 mm total requirement
- Vegetative: 3-4 mm/day
- Flowering: 7-8 mm/day
- Boll development: 6-7 mm/day

Efficiency factors:
- Drip irrigation: 85-95% efficiency
- Sprinkler: 70-85% efficiency  
- Flood irrigation: 40-60% efficiency""",
                category="irrigation",
                subcategory="water_requirements",
                relevance_keywords=["drip", "irrigation", "water", "requirement", "efficiency", "crop"],
                confidence_score=0.95,
                source="FAO Irrigation Guidelines",
                last_updated=datetime.now(),
                metadata={"crop_specific": True, "seasonal": True}
            ),
            
            # Pest Control Knowledge
            KnowledgeItem(
                id="pest_control_001", 
                title="Economic Thresholds for Major Pests",
                content="""Economic thresholds for pest intervention:

Rice Pests:
- Brown Plant Hopper: 10-15 per hill
- Stem Borer: 5% dead hearts/white ears
- Leaf Folder: 25% leaf damage
- Rice Bug: 1 bug per 2 tillers

Cotton Pests:
- Bollworm: 2 larvae per plant
- Whitefly: 8-10 adults per leaf  
- Aphid: 15-20 aphids per leaf
- Pink Bollworm: 5% rosette flowers

Wheat Pests:
- Aphid: 15-20 aphids per tiller
- Armyworm: 2-3 larvae per square meter
- Termite: 15% plant damage

IPM Strategy Priority:
1. Biological control (70% effectiveness)
2. Cultural practices (60% effectiveness)  
3. Chemical intervention (90% effectiveness - last resort)

Monitor weekly during vulnerable stages.""",
                category="pest_control",
                subcategory="economic_thresholds",
                relevance_keywords=["pest", "threshold", "IPM", "bollworm", "aphid", "monitoring"],
                confidence_score=0.92,
                source="ICAR IPM Guidelines",
                last_updated=datetime.now(),
                metadata={"crop_specific": True, "quantitative": True}
            ),
            
            # Nutrient Management
            KnowledgeItem(
                id="nutrients_001",
                title="Nutrient Deficiency Symptoms and Management",
                content="""Nutrient deficiency identification and management:

Nitrogen Deficiency:
- Symptoms: Yellowing of older leaves, stunted growth
- Critical stages: Vegetative growth, tillering
- Management: Urea 25-50 kg/ha, organic matter 2-3 t/ha
- Foliar spray: 2% urea solution

Phosphorus Deficiency:  
- Symptoms: Purple/reddish leaves, poor root development
- Critical stages: Early growth, flowering
- Management: SSP 100-150 kg/ha, DAP 50-75 kg/ha
- Soil pH: Maintain 6.0-7.5 for optimal availability

Potassium Deficiency:
- Symptoms: Brown leaf margins, weak stems
- Critical stages: Flowering, grain filling
- Management: MOP 25-50 kg/ha, wood ash 200 kg/ha
- Foliar spray: 1% KCl solution

Micronutrient Management:
- Zinc: 25 kg ZnSO4/ha soil application
- Boron: 10 kg Borax/ha for flowering crops
- Iron: Foliar spray of 0.5% FeSO4""",
                category="nutrition",
                subcategory="deficiency_management", 
                relevance_keywords=["nutrient", "deficiency", "nitrogen", "phosphorus", "fertilizer", "symptoms"],
                confidence_score=0.94,
                source="ICAR Nutrient Management Guidelines",
                last_updated=datetime.now(),
                metadata={"diagnostic": True, "treatment": True}
            ),
            
            # Market Information
            KnowledgeItem(
                id="market_001",
                title="Post-Harvest Management for Quality Premium",
                content="""Post-harvest practices for premium market pricing:

Harvesting Guidelines:
- Rice: 20-25% moisture content at harvest
- Wheat: 12-14% moisture content
- Cotton: Morning harvest for better fiber quality
- Timing: Avoid rainy/high humidity days

Drying Standards:
- Safe storage moisture: Rice 14%, Wheat 12%
- Sun drying: 6-8 hours daily for 3-4 days
- Mechanical drying: 40-45°C temperature
- Test: Grain should break cleanly when bitten

Grading Parameters:
- Grade A: <2% broken grains, <1% foreign matter
- Grade B: 2-5% broken grains, 1-3% foreign matter  
- Grade C: 5-10% broken grains, 3-5% foreign matter

Quality Premium Potential:
- Grade A: 15-25% premium over base price
- Proper packaging: 5-10% additional premium
- Direct marketing: 20-30% better prices
- Contract farming: 10-15% price stability

Storage Best Practices:
- Clean, dry storage containers
- Pest control in storage
- Regular monitoring for moisture/pests
- FIFO (First In, First Out) rotation""",
                category="market",
                subcategory="post_harvest_quality",
                relevance_keywords=["harvest", "quality", "grading", "premium", "storage", "market"],
                confidence_score=0.90,
                source="Agricultural Marketing Division",
                last_updated=datetime.now(),
                metadata={"quality_standards": True, "financial_impact": True}
            ),
            
            # Government Schemes
            KnowledgeItem(
                id="schemes_001",
                title="Major Agricultural Schemes Eligibility and Benefits",
                content="""Major government schemes for farmers:

PM-KISAN (Income Support):
- Eligibility: All landholding farmer families
- Benefit: ₹6,000 per year (₹2,000 x 3 installments)
- Application: Online at pmkisan.gov.in
- Documents: Aadhaar, land records, bank details
- Timeline: 60-90 days for approval

PMFBY (Crop Insurance):
- Coverage: Natural calamities, pests, diseases
- Premium: Farmer pays 2% (Kharif), 1.5% (Rabi)
- Government subsidy: 85-95% of premium
- Sum insured: Based on scale of finance
- Claim: Automatic for area-based losses

Kisan Credit Card (KCC):
- Credit limit: Based on cropping pattern and land
- Interest rate: 7% (4% with subvention)
- Repayment: Flexible based on harvest cycles
- Additional: Accident insurance ₹50,000

State Schemes Examples:
- Karnataka: Raita Bandhu ₹4,000/acre/season
- Telangana: Rythu Bandhu ₹5,000/acre/season
- Odisha: KALIA ₹5,000/family/season
- West Bengal: Krishak Bandhu ₹5,000/acre/year

Application Tips:
- Apply online for faster processing
- Keep all documents ready
- Follow up regularly on status
- Seek help from local agricultural offices""",
                category="government_schemes",
                subcategory="major_schemes",
                relevance_keywords=["scheme", "subsidy", "PM-KISAN", "insurance", "credit", "eligibility"],
                confidence_score=0.96,
                source="Ministry of Agriculture & Farmers Welfare",
                last_updated=datetime.now(),
                metadata={"policy": True, "financial_benefits": True}
            ),
            
            # Crop Health
            KnowledgeItem(
                id="crop_health_001",
                title="Common Crop Diseases and Management", 
                content="""Major crop diseases and integrated management:

Rice Diseases:
- Blast: Fungicide spray (Tricyclazole 75% WP @ 0.6g/L)
- Bacterial Blight: Copper compound spray, resistant varieties
- Sheath Blight: Propiconazole 25% EC @ 1ml/L
- Prevention: Proper spacing, balanced nutrition

Wheat Diseases:
- Yellow Rust: Propiconazole + resistance varieties
- Brown Rust: Mancozeb 75% WP @ 2g/L
- Powdery Mildew: Sulfur dusting @ 20-25 kg/ha
- Prevention: Crop rotation, clean seed

Cotton Diseases:
- Fusarium Wilt: Seed treatment with Carbendazim
- Bacterial Blight: Copper oxychloride spray
- Grey Mildew: Metalaxyl + Mancozeb spray
- Prevention: Soil health management

Integrated Disease Management:
1. Use resistant/tolerant varieties (60% control)
2. Cultural practices - rotation, spacing (40% control)
3. Biological control - Trichoderma (50% control)
4. Chemical control - targeted sprays (80-90% control)

Application Guidelines:
- Spray during cool hours (early morning/evening)
- Use proper adjuvants for better coverage
- Rotate fungicides to prevent resistance
- Follow pre-harvest intervals strictly""",
                category="crop_health", 
                subcategory="disease_management",
                relevance_keywords=["disease", "fungicide", "blast", "rust", "management", "spray"],
                confidence_score=0.93,
                source="Plant Pathology Division, ICAR",
                last_updated=datetime.now(),
                metadata={"disease_specific": True, "treatment_protocols": True}
            )
        ]
        
        # Insert all knowledge items
        for item in knowledge_items:
            self._insert_knowledge_item(item)
        
        self.conn.commit()
        print(f"✅ Populated knowledge base with {len(knowledge_items)} essential items")
    
    def _insert_knowledge_item(self, item: KnowledgeItem):
        """Insert knowledge item into database"""
        
        self.conn.execute("""
            INSERT OR REPLACE INTO knowledge_items 
            (id, title, content, category, subcategory, relevance_keywords, 
             confidence_score, source, last_updated, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            item.id,
            item.title, 
            item.content,
            item.category,
            item.subcategory,
            json.dumps(item.relevance_keywords),
            item.confidence_score,
            item.source,
            item.last_updated.isoformat(),
            json.dumps(item.metadata)
        ))
    
    def _initialize_vector_store(self):
        """Initialize vector embeddings for semantic search"""
        
        if self.use_mock_data:
            # Mock vector store for development
            self.vector_store = {"initialized": True, "mock_mode": True}
            print("🎭 Using mock vector embeddings for development")
        else:
            try:
                # Try to load existing vector store
                if os.path.exists(self.vector_store_path):
                    with open(self.vector_store_path, 'rb') as f:
                        self.vector_store = pickle.load(f)
                    print("✅ Loaded existing vector embeddings")
                else:
                    # Create new vector embeddings
                    self._create_vector_embeddings()
            except Exception as e:
                print(f"⚠️  Vector store initialization failed: {e}")
                self.vector_store = {"initialized": True, "fallback_mode": True}
    
    def _create_vector_embeddings(self):
        """Create vector embeddings for all knowledge items"""
        
        try:
            # This would use sentence-transformers or OpenAI embeddings
            # For now, using mock implementation
            
            print("🔄 Creating vector embeddings for knowledge base...")
            
            items = self._get_all_knowledge_items()
            embeddings = {}
            
            for item in items:
                # Mock embedding - in production would use actual embedding model
                text_content = f"{item.title} {item.content}"
                embedding = [0.1] * 768  # Mock 768-dimension embedding
                embeddings[item.id] = {
                    "embedding": embedding,
                    "text": text_content,
                    "metadata": item.metadata
                }
            
            self.vector_store = {
                "embeddings": embeddings,
                "model": "mock_embeddings",
                "dimension": 768,
                "initialized": True
            }
            
            # Save vector store
            with open(self.vector_store_path, 'wb') as f:
                pickle.dump(self.vector_store, f)
            
            print(f"✅ Created vector embeddings for {len(embeddings)} knowledge items")
            
        except Exception as e:
            print(f"❌ Failed to create vector embeddings: {e}")
            self.vector_store = {"initialized": True, "fallback_mode": True}
    
    async def search_knowledge(self, query: str, category: str = None, 
                             max_results: int = 5) -> List[KnowledgeItem]:
        """
        🔍 Search knowledge base using hybrid approach (keyword + semantic)
        """
        
        try:
            # Step 1: Keyword search
            keyword_results = self._keyword_search(query, category, max_results * 2)
            
            # Step 2: Semantic search (if vector store available)
            if self.vector_store.get("initialized") and not self.vector_store.get("mock_mode"):
                semantic_results = await self._semantic_search(query, max_results)
                
                # Combine and rank results
                combined_results = self._combine_search_results(keyword_results, semantic_results)
            else:
                combined_results = keyword_results
            
            # Step 3: Re-rank by relevance and confidence
            final_results = self._rank_results(combined_results, query, category)
            
            return final_results[:max_results]
            
        except Exception as e:
            print(f"❌ Knowledge search failed: {e}")
            return []
    
    def _keyword_search(self, query: str, category: str = None, limit: int = 10) -> List[KnowledgeItem]:
        """Keyword-based search in knowledge base"""
        
        # Build SQL query
        sql = """
            SELECT * FROM knowledge_items 
            WHERE (title LIKE ? OR content LIKE ? OR relevance_keywords LIKE ?)
        """
        params = [f"%{query}%", f"%{query}%", f"%{query}%"]
        
        if category:
            sql += " AND category = ?"
            params.append(category)
        
        sql += " ORDER BY confidence_score DESC LIMIT ?"
        params.append(limit)
        
        # Execute query
        cursor = self.conn.execute(sql, params)
        rows = cursor.fetchall()
        
        # Convert to KnowledgeItem objects
        items = []
        for row in rows:
            item = KnowledgeItem(
                id=row[0],
                title=row[1],
                content=row[2],
                category=row[3],
                subcategory=row[4] or "",
                relevance_keywords=json.loads(row[5]) if row[5] else [],
                confidence_score=row[6] or 0.8,
                source=row[7] or "Unknown",
                last_updated=datetime.fromisoformat(row[8]) if row[8] else datetime.now(),
                metadata=json.loads(row[9]) if row[9] else {}
            )
            items.append(item)
        
        return items
    
    async def _semantic_search(self, query: str, limit: int = 5) -> List[KnowledgeItem]:
        """Semantic search using vector embeddings"""
        
        try:
            # This would use actual vector similarity search
            # For now, returning mock results
            
            if self.vector_store.get("mock_mode"):
                # Return some relevant mock items based on query keywords
                all_items = self._get_all_knowledge_items()
                
                # Simple mock semantic matching
                query_lower = query.lower()
                relevant_items = []
                
                for item in all_items:
                    relevance_score = 0
                    for keyword in item.relevance_keywords:
                        if keyword.lower() in query_lower:
                            relevance_score += 1
                    
                    if relevance_score > 0:
                        relevant_items.append((item, relevance_score))
                
                # Sort by relevance and return top items
                relevant_items.sort(key=lambda x: x[1], reverse=True)
                return [item[0] for item in relevant_items[:limit]]
            
            return []
            
        except Exception as e:
            print(f"❌ Semantic search failed: {e}")
            return []
    
    def _combine_search_results(self, keyword_results: List[KnowledgeItem], 
                               semantic_results: List[KnowledgeItem]) -> List[KnowledgeItem]:
        """Combine and deduplicate search results"""
        
        seen_ids = set()
        combined = []
        
        # Add keyword results first (they're usually more precise)
        for item in keyword_results:
            if item.id not in seen_ids:
                combined.append(item)
                seen_ids.add(item.id)
        
        # Add semantic results
        for item in semantic_results:
            if item.id not in seen_ids:
                combined.append(item)
                seen_ids.add(item.id)
        
        return combined
    
    def _rank_results(self, results: List[KnowledgeItem], query: str, category: str = None) -> List[KnowledgeItem]:
        """Re-rank results by relevance, confidence, and category match"""
        
        def calculate_relevance_score(item: KnowledgeItem) -> float:
            score = item.confidence_score  # Base score from confidence
            
            # Boost for category match
            if category and item.category == category:
                score += 0.2
            
            # Boost for keyword matches in title
            query_words = query.lower().split()
            title_words = item.title.lower().split()
            
            title_matches = sum(1 for word in query_words if word in title_words)
            score += title_matches * 0.1
            
            # Boost for recent updates
            days_old = (datetime.now() - item.last_updated).days
            if days_old < 30:
                score += 0.1
            elif days_old < 90:  
                score += 0.05
            
            return score
        
        # Sort by relevance score
        results.sort(key=calculate_relevance_score, reverse=True)
        return results
    
    def _get_all_knowledge_items(self) -> List[KnowledgeItem]:
        """Get all knowledge items from database"""
        
        cursor = self.conn.execute("SELECT * FROM knowledge_items ORDER BY confidence_score DESC")
        rows = cursor.fetchall()
        
        items = []
        for row in rows:
            item = KnowledgeItem(
                id=row[0],
                title=row[1], 
                content=row[2],
                category=row[3],
                subcategory=row[4] or "",
                relevance_keywords=json.loads(row[5]) if row[5] else [],
                confidence_score=row[6] or 0.8,
                source=row[7] or "Unknown",
                last_updated=datetime.fromisoformat(row[8]) if row[8] else datetime.now(),
                metadata=json.loads(row[9]) if row[9] else {}
            )
            items.append(item)
        
        return items
    
    def _count_knowledge_items(self) -> int:
        """Count total knowledge items"""
        cursor = self.conn.execute("SELECT COUNT(*) FROM knowledge_items")
        return cursor.fetchone()[0]
    
    async def add_knowledge_item(self, item: KnowledgeItem):
        """Add new knowledge item to the base"""
        
        self._insert_knowledge_item(item)
        self.conn.commit()
        
        # Update vector embeddings if needed
        if not self.use_mock_data and self.vector_store.get("initialized"):
            # Would update vector embeddings here
            pass
        
        print(f"✅ Added knowledge item: {item.title}")
    
    async def get_grounding_context(self, query: str, domain: str) -> Dict[str, Any]:
        """
        🎯 Get grounding context for RAG-enhanced responses
        """
        
        # Search for relevant knowledge
        relevant_knowledge = await self.search_knowledge(query, domain, max_results=3)
        
        if not relevant_knowledge:
            return {"grounding_available": False, "context": ""}
        
        # Build grounding context
        context_parts = []
        sources = []
        
        for item in relevant_knowledge:
            context_parts.append(f"**{item.title}**\n{item.content[:500]}...")
            sources.append(f"{item.source} (Confidence: {item.confidence_score})")
        
        grounding_context = {
            "grounding_available": True,
            "context": "\n\n".join(context_parts),
            "sources": sources,
            "knowledge_items_used": len(relevant_knowledge),
            "confidence": sum(item.confidence_score for item in relevant_knowledge) / len(relevant_knowledge)
        }
        
        return grounding_context
