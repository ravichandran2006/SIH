
# Import our basic systems
from src.core.system_orchestrator import FarmAIAdvisorSystem
from src.intelligence.recommendation_engine import RecommendationEngine

# Initialize middleware
from src.api.middleware import setup_middleware
# In your main.py, update the imports and CORS setup:
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn
import os
from datetime import datetime
from typing import Dict, Any

# Import our enhanced systems
from src.core.system_orchestrator import FarmAIAdvisorSystem
from src.intelligence.recommendation_engine import IntelligentRecommendationEngine
@asynccontextmanager
async def lifespan(app: FastAPI):
    '''Application lifespan management'''
    
    print('🚀 Starting FarmAI Advisor API Server...')
    
    # Initialize core systems
    global farmai_system, intelligence_engine
    
    try:
        farmai_system = FarmAIAdvisorSystem()
        print('✅ FarmAI core system initialized')
        
        intelligence_engine = IntelligentRecommendationEngine()
        print('✅ Intelligence engine initialized')
        
        print('🎉 FarmAI Advisor API Server ready for requests!')
        
        yield
        
    except Exception as e:
        print(f'❌ Startup failed: {str(e)}')
        raise e
    finally:
        print('🔄 Shutting down FarmAI Advisor API Server...')

# Create FastAPI application
app = FastAPI(
    title='🌾 FarmAI Advisor API',
    description='Intelligent Agricultural Advisory System',
    version='2.0.0',
    lifespan=lifespan
)

# 🔧 ENHANCED CORS Setup - Add this RIGHT AFTER creating app
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:8081", 
        "http://localhost:19000",
        "http://localhost:19001",
        "http://localhost:19006",
        "exp://localhost:19000",
        "exp://10.169.144.174:19000",
        "http://10.169.144.174:8081",
        "http://10.169.144.174:3000",
        "http://10.169.144.174:5000",  # Your auth backend
        "*"  # Allow all for development
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],  # Explicitly allow OPTIONS
    allow_headers=["*"],
)

print("🔧 CORS configured for React Native development")

# Rest of your main.py code continues...

# Global system instances
farmai_system = None
intelligence_engine = None


# Create FastAPI application
app = FastAPI(
    title=' FarmAI Advisor API',
    description='Intelligent Agricultural Advisory System',
    version='1.0.0',
    lifespan=lifespan
)

# Setup middleware
setup_middleware(app)

@app.get('/')
async def root():
    ''' API Root'''
    return {
        'service': ' FarmAI Advisor API',
        'status': ' Operational',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat()
    }

@app.get('/api/v1/health/status')
async def get_health_status():
    ''' System health check'''
    return {
        'overall_status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'components': {
            'farmai_core': {'status': 'operational'},
            'intelligence_engine': {'status': 'operational'}
        }
    }

@app.post('/api/v1/recommendations/generate')
async def generate_recommendations(request: Dict[str, Any]):
    ''' Generate recommendations'''
    try:
        farmer_id = request.get('farmer_id', 'demo_farmer')
        realtime_data = request.get('realtime_data', {})
        
        farmer_context = {
            'farmer_id': farmer_id,
            'name': 'Demo Farmer'
        }
        
        recommendations = await farmai_system.process_farmer_request(farmer_context, realtime_data)
        
        return {
            'farmer_id': farmer_id,
            'total_recommendations': len(recommendations),
            'recommendations': recommendations,
            'generated_at': datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post('/api/v1/farmers/register')
async def register_farmer(farmer_data: Dict[str, Any]):
    ''' Register farmer'''
    return {
        'farmer_id': farmer_data.get('phone_number', '+919876543210'),
        'name': farmer_data.get('name', 'Demo Farmer'),
        'status': 'active',
        'created_at': datetime.now().isoformat()
    }

if __name__ == '__main__':
    uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)
