# src/core/proactive_monitor.py
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List
import json

class ProactiveMonitoringSystem:
    """
    🎯 PROACTIVE monitoring system that automatically triggers recommendations
    """
    
    def __init__(self, farmai_system, intelligence_engine):
        self.farmai_system = farmai_system
        self.intelligence_engine = intelligence_engine
        self.monitoring_active = True
        self.farmer_profiles = {}
        self.last_check_times = {}
        self.alert_history = {}  # Track sent alerts to avoid spam
        
        print("🎯 Proactive Monitoring System initialized - Auto-trigger enabled")
    
    async def start_monitoring(self):
        """🔄 Start continuous monitoring loop"""
        
        print("🔄 Starting proactive monitoring - checking every 60 seconds")
        
        while self.monitoring_active:
            try:
                active_farmers = await self._get_active_farmers()
                
                for farmer_id in active_farmers:
                    await self._check_farmer_conditions(farmer_id)
                
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                print(f"❌ Monitoring error: {str(e)}")
                await asyncio.sleep(120)  # Wait longer on error
    
    async def _get_active_farmers(self) -> List[str]:
        """📋 Get list of active farmers to monitor"""
        return list(self.farmer_profiles.keys())
    
    async def _check_farmer_conditions(self, farmer_id: str):
        """🔍 Check individual farmer's conditions"""
        
        try:
            farmer_profile = self.farmer_profiles.get(farmer_id)
            if not farmer_profile:
                return
            
            # Get simulated real-time data
            realtime_data = await self._get_farmer_realtime_data(farmer_id)
            
            # Check if conditions warrant recommendations
            should_trigger, triggers = self._evaluate_trigger_conditions(farmer_profile, realtime_data)
            
            if should_trigger:
                # Check if we haven't sent similar alert recently
                if not self._is_recent_duplicate(farmer_id, triggers):
                    await self._auto_generate_recommendations(farmer_id, farmer_profile, realtime_data, triggers)
                    self._record_alert(farmer_id, triggers)
                
                self.last_check_times[farmer_id] = datetime.now()
                
        except Exception as e:
            print(f"❌ Error checking farmer {farmer_id}: {str(e)}")
    
    async def _get_farmer_realtime_data(self, farmer_id: str) -> Dict[str, Any]:
        """🌡️ Simulate realistic sensor data with daily/seasonal patterns"""
        
        import random
        from datetime import datetime
        
        current_hour = datetime.now().hour
        current_month = datetime.now().month
        
        # Create farmer-specific but varying data
        farmer_seed = hash(farmer_id) % 100
        
        # Daily temperature pattern
        if 6 <= current_hour <= 18:  # Daytime
            base_temp = 25 + (current_hour - 6) * 1.5
        else:  # Nighttime
            base_temp = 22 - abs(current_hour - 18) * 0.5
        
        # Seasonal adjustments
        seasonal_temp_adj = 0
        seasonal_humidity_adj = 0
        if current_month in [3, 4, 5]:  # Summer
            seasonal_temp_adj = 10
            seasonal_humidity_adj = -15
        elif current_month in [6, 7, 8, 9]:  # Monsoon
            seasonal_temp_adj = -5
            seasonal_humidity_adj = 20
        elif current_month in [12, 1, 2]:  # Winter
            seasonal_temp_adj = -8
            seasonal_humidity_adj = -10
        
        # Simulate realistic varying conditions
        soil_moisture = max(15, min(85, 50 + farmer_seed % 20 + random.randint(-15, 5)))
        temperature = max(15, min(45, base_temp + seasonal_temp_adj + random.randint(-3, 3)))
        humidity = max(30, min(95, 70 + seasonal_humidity_adj + random.randint(-10, 10)))
        
        # Crop stage progression (simulated)
        stages = ["germination", "vegetative", "flowering", "grain_filling", "maturity"]
        stage_index = (farmer_seed + int(datetime.now().timestamp() / 86400)) % len(stages)
        
        return {
            "soil_moisture": soil_moisture,
            "temperature": temperature,
            "humidity": humidity,
            "wind_speed": random.randint(2, 15),
            "crop_stage": stages[stage_index],
            "weather_forecast": random.choice(["sunny", "cloudy", "light_rain", "heavy_rain"]),
            "pest_reports_nearby": random.choice([True, False, False, False]),  # 25% chance
            "market_price_trend": random.choice(["rising", "falling", "stable"]),
            "last_irrigation": f"{random.randint(1, 7)}_days_ago",
            "last_fertilizer": f"{random.randint(7, 30)}_days_ago",
            "crop_health_score": max(60, min(95, 80 + farmer_seed % 10 + random.randint(-10, 10))),
            "timestamp": datetime.now().isoformat()
        }
    
    def _evaluate_trigger_conditions(self, farmer_profile: Dict, realtime_data: Dict) -> tuple:
        """🎯 Evaluate if conditions warrant automatic recommendations"""
        
        triggers = []
        should_trigger = False
        
        # Get farmer specifics
        crop = farmer_profile.get("farm_details", {}).get("primary_crop", "rice")
        farmer_name = farmer_profile.get("name", "Farmer")
        soil_moisture = realtime_data.get("soil_moisture", 50)
        temperature = realtime_data.get("temperature", 30)
        humidity = realtime_data.get("humidity", 70)
        crop_stage = realtime_data.get("crop_stage", "vegetative")
        pest_reports = realtime_data.get("pest_reports_nearby", False)
        crop_health = realtime_data.get("crop_health_score", 80)
        
        # CRITICAL IRRIGATION TRIGGERS
        irrigation_thresholds = {"rice": 25, "wheat": 20, "cotton": 30}
        critical_threshold = irrigation_thresholds.get(crop, 25)
        
        if soil_moisture < critical_threshold:
            triggers.append("critical_irrigation_needed")
            should_trigger = True
        elif soil_moisture < critical_threshold + 10 and crop_stage in ["flowering", "grain_filling"]:
            triggers.append("sensitive_stage_irrigation")
            should_trigger = True
        
        # PEST RISK TRIGGERS
        if humidity > 85 and 25 <= temperature <= 35:
            triggers.append("optimal_pest_conditions")
            should_trigger = True
        
        if pest_reports and crop_stage in ["flowering", "grain_filling", "fruiting"]:
            triggers.append("pest_outbreak_vulnerable_stage")
            should_trigger = True
        
        # EXTREME WEATHER TRIGGERS
        if temperature > 40:
            triggers.append("heatwave_alert")
            should_trigger = True
        elif temperature < 10:
            triggers.append("cold_wave_alert")
            should_trigger = True
        
        # CROP HEALTH TRIGGERS
        if crop_health < 70:
            triggers.append("crop_health_declining")
            should_trigger = True
        
        # CRITICAL STAGE TRIGGERS
        if crop_stage == "flowering" and (humidity < 50 or humidity > 90):
            triggers.append("flowering_stage_stress")
            should_trigger = True
        
        return should_trigger, triggers
    
    def _is_recent_duplicate(self, farmer_id: str, triggers: List[str]) -> bool:
        """Check if similar alert was sent recently"""
        
        if farmer_id not in self.alert_history:
            return False
        
        recent_alerts = self.alert_history[farmer_id]
        cutoff_time = datetime.now() - timedelta(hours=2)  # Don't repeat within 2 hours
        
        for alert_time, alert_triggers in recent_alerts:
            if alert_time > cutoff_time and set(triggers) & set(alert_triggers):
                return True  # Similar alert sent recently
        
        return False
    
    def _record_alert(self, farmer_id: str, triggers: List[str]):
        """Record that we sent an alert"""
        
        if farmer_id not in self.alert_history:
            self.alert_history[farmer_id] = []
        
        self.alert_history[farmer_id].append((datetime.now(), triggers))
        
        # Keep only recent alerts (last 24 hours)
        cutoff_time = datetime.now() - timedelta(hours=24)
        self.alert_history[farmer_id] = [
            (time, triggers) for time, triggers in self.alert_history[farmer_id]
            if time > cutoff_time
        ]
    
    async def _auto_generate_recommendations(self, farmer_id: str, farmer_profile: Dict, realtime_data: Dict, triggers: List[str]):
        """🚀 Automatically generate and deliver recommendations"""
        
        farmer_name = farmer_profile.get("name", "Farmer")
        print(f"🎯 AUTO-TRIGGERING for {farmer_name} ({farmer_id})")
        print(f"   Triggers: {', '.join(triggers)}")
        
        try:
            # Generate personalized recommendations
            recommendations = await self.intelligence_engine.generate_personalized_recommendations(
                farmer_profile, realtime_data
            )
            
            if recommendations:
                print(f"📱 AUTO-GENERATED {len(recommendations)} recommendations:")
                for rec in recommendations:
                    print(f"   🤖 {rec['priority']} - {rec['domain']}: {rec['title']}")
                
                # In production, automatically send via:
                # - Push notification to mobile app
                # - SMS to farmer's phone  
                # - WhatsApp message
                # - Email alert
                # - Add to farmer's dashboard
                
                # For now, just log the proactive alert
                print(f"📲 PROACTIVE ALERT sent to {farmer_name}")
                
            return recommendations
            
        except Exception as e:
            print(f"❌ Error generating auto recommendations for {farmer_id}: {str(e)}")
            return []
    
    def add_farmer_for_monitoring(self, farmer_id: str, farmer_profile: Dict):
        """➕ Add farmer to proactive monitoring"""
        
        self.farmer_profiles[farmer_id] = farmer_profile
        self.last_check_times[farmer_id] = datetime.now()
        farmer_name = farmer_profile.get("name", "Farmer")
        print(f"✅ Added {farmer_name} ({farmer_id}) to proactive monitoring")
    
    def stop_monitoring(self):
        """⏹️ Stop proactive monitoring"""
        self.monitoring_active = False
        print("⏹️ Proactive monitoring stopped")

# Will be initialized by system orchestrator
proactive_monitor = None
