# scripts/test_personalization.py
import asyncio
import json
from src.core.system_orchestrator import system

async def test_personalized_recommendations():
    """🧪 Test that different farmers get different recommendations"""
    
    print("🧪 TESTING REAL PERSONALIZATION")
    print("=" * 50)
    
    # Test farmer 1: Rice farmer, small farm, Karnataka
    farmer1 = {
        "farmer_id": "test_rice_farmer",
        "name": "Rajesh Kumar",
        "location": {
            "state": "Karnataka", 
            "district": "Bangalore Rural"
        },
        "farm_details": {
            "total_land_ha": 2.0,
            "primary_crop": "rice",
            "soil_type": "loamy",
            "farming_experience_years": 10
        }
    }
    
    realtime_data1 = {
        "soil_moisture": 22,  # Below rice threshold
        "temperature": 35,
        "humidity": 85,
        "crop_stage": "flowering"
    }
    
    # Test farmer 2: Wheat farmer, large farm, Punjab  
    farmer2 = {
        "farmer_id": "test_wheat_farmer", 
        "name": "Hardeep Singh",
        "location": {
            "state": "Punjab",
            "district": "Ludhiana"
        },
        "farm_details": {
            "total_land_ha": 10.0,
            "primary_crop": "wheat", 
            "soil_type": "alluvial",
            "farming_experience_years": 25
        }
    }
    
    realtime_data2 = {
        "soil_moisture": 18,  # Below wheat threshold
        "temperature": 32,
        "humidity": 70,
        "crop_stage": "jointing"
    }
    
    # Test farmer 3: Cotton farmer, medium farm, Maharashtra
    farmer3 = {
        "farmer_id": "test_cotton_farmer",
        "name": "Suresh Patil", 
        "location": {
            "state": "Maharashtra",
            "district": "Aurangabad"
        },
        "farm_details": {
            "total_land_ha": 5.0,
            "primary_crop": "cotton",
            "soil_type": "black_soil", 
            "farming_experience_years": 15
        }
    }
    
    realtime_data3 = {
        "soil_moisture": 28,  # Below cotton threshold
        "temperature": 38,
        "humidity": 80,
        "crop_stage": "flowering"
    }
    
    # Generate recommendations for each farmer
    print("🌾 Testing Rice Farmer (Karnataka, 2ha)")
    recs1 = await system.process_farmer_request(farmer1, realtime_data1)
    
    print("\n🌾 Testing Wheat Farmer (Punjab, 10ha)")
    recs2 = await system.process_farmer_request(farmer2, realtime_data2) 
    
    print("\n🌾 Testing Cotton Farmer (Maharashtra, 5ha)")
    recs3 = await system.process_farmer_request(farmer3, realtime_data3)
    
    # Analyze personalization
    print("\n" + "=" * 50)
    print("🎯 PERSONALIZATION ANALYSIS")
    print("=" * 50)
    
    for i, (farmer, recs) in enumerate([(farmer1, recs1), (farmer2, recs2), (farmer3, recs3)], 1):
        print(f"\n👨‍🌾 FARMER {i}: {farmer['name']}")
        print(f"   📍 Location: {farmer['location']['district']}, {farmer['location']['state']}")
        print(f"   🌾 Crop: {farmer['farm_details']['primary_crop']}")
        print(f"   🏞️ Farm size: {farmer['farm_details']['total_land_ha']}ha")
        
        if recs:
            for j, rec in enumerate(recs):
                print(f"\n   🤖 RECOMMENDATION {j+1}:")
                print(f"      Title: {rec['title']}")
                print(f"      Priority: {rec['priority']}")
                print(f"      Domain: {rec['domain']}")
                
                if 'personalization_factors' in rec:
                    print(f"      🎯 Personalized for:")
                    for factor in rec['personalization_factors']:
                        print(f"         • {factor}")
                        
                # Show water amount differences
                if 'detailed_guidance' in rec and 'personalized_details' in rec['detailed_guidance']:
                    details = rec['detailed_guidance']['personalized_details']
                    if 'water_amount' in details:
                        print(f"      💧 Water needed: {details['water_amount']}")
                    if 'estimated_cost' in details:
                        print(f"      💰 Cost: {details['estimated_cost']}")
        else:
            print("   ❌ No recommendations generated")
    
    print("\n" + "=" * 50)
    print("✅ PERSONALIZATION TEST COMPLETE")
    print("=" * 50)

if __name__ == "__main__":
    asyncio.run(test_personalized_recommendations())
