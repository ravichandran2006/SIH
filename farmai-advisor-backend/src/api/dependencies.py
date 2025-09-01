from typing import Optional
from fastapi import Depends
from src.core.system_orchestrator import system as farmai_system
from src.intelligence.recommendation_engine import RecommendationEngine

# Create intelligence engine instance
intelligence_engine = RecommendationEngine()

async def get_farmai_system():
    return farmai_system

async def get_intelligence_engine():
    return intelligence_engine
