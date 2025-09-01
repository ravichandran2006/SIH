# src/api/middleware.py - REPLACE ENTIRE FILE
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

def setup_middleware(app: FastAPI):
    """🔧 Setup comprehensive CORS middleware for React Native"""
    
    # Configure CORS for React Native apps
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",          # React web
            "http://localhost:8081",          # Expo web
            "http://localhost:19000",         # Expo dev server
            "http://localhost:19001",         # Expo dev server alt
            "http://localhost:19006",         # Expo web
            "exp://localhost:19000",          # Expo app
            "exp://10.169.144.174:19000",     # Your IP Expo
            "http://10.169.144.174:8081",     # Your IP web
            "http://10.169.144.174:3000",     # Your IP React
            "*"  # Allow all origins for development (remove in production)
        ],
        allow_credentials=True,
        allow_methods=["*"],  # Allow all HTTP methods
        allow_headers=["*"],  # Allow all headers
    )
    
    print("🔧 CORS middleware configured for React Native")
