// FarmerApp_frontend/components/FarmAITestScreen.js
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  ScrollView,
  Alert,
  StyleSheet,
  ActivityIndicator
} from 'react-native';
import { FarmAIClient } from '../api/FarmAIClient';

const FarmAITestScreen = () => {
  const [connectionStatus, setConnectionStatus] = useState('Checking...');
  const [farmer, setFarmer] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [systemHealth, setSystemHealth] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    initializeConnection();
  }, []);

  const initializeConnection = async () => {
    try {
      // Test connection
      const connectionResult = await FarmAIClient.testConnection();
      setConnectionStatus(`🟢 Connected: ${connectionResult.service}`);
      
      // Get system health
      const health = await FarmAIClient.getSystemHealth();
      setSystemHealth(health);
      
    } catch (error) {
      setConnectionStatus('❌ Connection Failed: Make sure backend is running');
    }
  };

  const handleRegisterTestFarmer = async () => {
    setLoading(true);
    try {
      const testFarmer = {
        name: "Rajesh Kumar",
        phone_number: "+919876543210",
        location: {
          coordinates: { lat: 12.9716, lon: 77.5946 },
          state: "Karnataka",
          district: "Bangalore Rural",
          village: "Hesaraghatta"
        },
        farm_details: {
          total_land_ha: 2.5,
          primary_crop: "rice",
          crops_grown: ["rice", "wheat"],
          soil_type: "loamy",
          irrigation_method: "drip",
          farming_experience_years: 15,
          expected_yield: 6.0,
          planting_date: "2024-06-15",
          target_yield: 7.0,
          farmer_category: "small"
        },
        preferences: {
          notification_method: "sms",
          language: "english",
          notification_time: "08:00",
          advisory_frequency: "daily"
        }
      };

      const result = await FarmAIClient.registerFarmer(testFarmer);
      setFarmer(result);
      Alert.alert("✅ Success", `Farmer registered: ${result.name}`);
    } catch (error) {
      Alert.alert("❌ Error", error.message);
    }
    setLoading(false);
  };

  const handleIrrigationTest = async () => {
    if (!farmer) {
      Alert.alert("❌ Error", "Register a farmer first");
      return;
    }

    setLoading(true);
    try {
      const irrigationData = {
        soil_moisture: 18,          // Very low - urgent irrigation needed
        temperature: 39,            // Very high temperature
        humidity: 65,              // Moderate humidity
        wind_speed: 12,            // High wind
        crop_stage: "flowering",   // Critical stage
        weather_forecast: "sunny",
        last_irrigation: "4_days_ago",
        crop_health_score: 75
      };

      const result = await FarmAIClient.generateRecommendations(
        farmer.farmer_id, 
        irrigationData,
        'irrigation'
      );
      
      setRecommendations(result.recommendations);
      Alert.alert("🚿 Irrigation Test", `Generated ${result.total_recommendations} irrigation recommendations!`);
    } catch (error) {
      Alert.alert("❌ Error", error.message);
    }
    setLoading(false);
  };

  const handlePestControlTest = async () => {
    if (!farmer) {
      Alert.alert("❌ Error", "Register a farmer first");
      return;
    }

    setLoading(true);
    try {
      const pestData = {
        humidity: 92,              // Very high - pest risk
        temperature: 28,           // Optimal for pests
        crop_stage: "vegetative",  // Vulnerable stage
        recent_rainfall: "heavy",
        pest_reports_nearby: true,
        leaf_damage_visible: true,
        crop_health_score: 60
      };

      const result = await FarmAIClient.generateRecommendations(
        farmer.farmer_id, 
        pestData,
        'pest_control'
      );
      
      setRecommendations(result.recommendations);
      Alert.alert("🐛 Pest Control Test", `Generated ${result.total_recommendations} pest control recommendations!`);
    } catch (error) {
      Alert.alert("❌ Error", error.message);
    }
    setLoading(false);
  };

  const handleGeneralRecommendations = async () => {
    if (!farmer) {
      Alert.alert("❌ Error", "Register a farmer first");
      return;
    }

    setLoading(true);
    try {
      const generalData = {
        soil_moisture: 35,
        temperature: 32,
        humidity: 78,
        crop_stage: "maturity",
        weather_forecast: "partly_cloudy",
        market_price_trend: "rising",
        crop_health_score: 85
      };

      const result = await FarmAIClient.generateRecommendations(
        farmer.farmer_id, 
        generalData
      );
      
      setRecommendations(result.recommendations);
      Alert.alert("🤖 General Test", `Generated ${result.total_recommendations} recommendations across all domains!`);
    } catch (error) {
      Alert.alert("❌ Error", error.message);
    }
    setLoading(false);
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'URGENT': return '#FF5722';
      case 'HIGH': return '#FF9800';
      case 'MEDIUM': return '#2196F3';
      default: return '#4CAF50';
    }
  };

  const getDomainEmoji = (domain) => {
    switch (domain) {
      case 'irrigation': return '🚿';
      case 'pest_control': return '🐛';
      case 'crop_health': return '🌱';
      case 'market_advice': return '💰';
      case 'government_schemes': return '🏛️';
      default: return '🤖';
    }
  };

  return (
    <ScrollView style={styles.container}>
      <Text style={styles.title}>🌾 FarmAI Integration Test</Text>
      
      {/* Connection Status */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>🔗 Connection Status</Text>
        <Text style={styles.status}>{connectionStatus}</Text>
        {systemHealth && (
          <Text style={styles.healthStatus}>
            System: {systemHealth.overall_status} • Components: {Object.keys(systemHealth.components).length}
          </Text>
        )}
      </View>

      {/* Farmer Registration */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>👨‍🌾 Farmer Registration</Text>
        <TouchableOpacity 
          style={styles.button} 
          onPress={handleRegisterTestFarmer}
          disabled={loading}
        >
          <Text style={styles.buttonText}>Register Test Farmer</Text>
        </TouchableOpacity>
        
        {farmer && (
          <View style={styles.farmerInfo}>
            <Text style={styles.farmerName}>✅ {farmer.name}</Text>
            <Text style={styles.farmerDetails}>ID: {farmer.farmer_id}</Text>
            <Text style={styles.farmerDetails}>Status: {farmer.status}</Text>
          </View>
        )}
      </View>

      {/* AI Recommendation Tests */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>🤖 AI Recommendation Tests</Text>
        
        <TouchableOpacity 
          style={[styles.button, styles.irrigationButton]} 
          onPress={handleIrrigationTest}
          disabled={loading || !farmer}
        >
          <Text style={styles.buttonText}>🚿 Test Irrigation AI</Text>
        </TouchableOpacity>
        
        <TouchableOpacity 
          style={[styles.button, styles.pestButton]} 
          onPress={handlePestControlTest}
          disabled={loading || !farmer}
        >
          <Text style={styles.buttonText}>🐛 Test Pest Control AI</Text>
        </TouchableOpacity>
        
        <TouchableOpacity 
          style={[styles.button, styles.generalButton]} 
          onPress={handleGeneralRecommendations}
          disabled={loading || !farmer}
        >
          <Text style={styles.buttonText}>🤖 Test Multi-Domain AI</Text>
        </TouchableOpacity>
      </View>

      {/* Loading Indicator */}
      {loading && (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#4CAF50" />
          <Text style={styles.loadingText}>FarmAI is thinking...</Text>
        </View>
      )}

      {/* Recommendations Display */}
      {recommendations.length > 0 && (
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>📋 AI Recommendations</Text>
          {recommendations.map((rec, index) => (
            <View key={index} style={styles.recommendation}>
              <View style={styles.recHeader}>
                <Text style={styles.recEmoji}>{getDomainEmoji(rec.domain)}</Text>
                <View style={styles.recHeaderText}>
                  <Text style={styles.recTitle}>{rec.title}</Text>
                  <Text style={styles.recDomain}>{rec.domain.replace('_', ' ').toUpperCase()}</Text>
                </View>
                <View style={[styles.priorityBadge, { backgroundColor: getPriorityColor(rec.priority) }]}>
                  <Text style={styles.priorityText}>{rec.priority}</Text>
                </View>
              </View>
              
              <View style={styles.recContent}>
                <Text style={styles.recMessage}>
                  {rec.detailed_guidance?.message || 'AI-powered agricultural guidance'}
                </Text>
                
                <View style={styles.recMetrics}>
                  <Text style={styles.metric}>🎯 Confidence: {Math.round(rec.confidence * 100)}%</Text>
                  <Text style={styles.metric}>📈 Impact: {rec.estimated_impact}</Text>
                </View>
                
                {rec.detailed_guidance?.actions && (
                  <View style={styles.actionsContainer}>
                    <Text style={styles.actionsTitle}>📋 Actions:</Text>
                    {rec.detailed_guidance.actions.map((action, idx) => (
                      <Text key={idx} style={styles.actionItem}>• {action}</Text>
                    ))}
                  </View>
                )}
              </View>
            </View>
          ))}
        </View>
      )}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8f9fa',
    padding: 16,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 20,
    color: '#2e7d32',
  },
  section: {
    backgroundColor: 'white',
    padding: 16,
    borderRadius: 12,
    marginBottom: 16,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 12,
    color: '#1976d2',
  },
  status: {
    fontSize: 14,
    color: '#666',
    marginBottom: 8,
  },
  healthStatus: {
    fontSize: 12,
    color: '#888',
  },
  button: {
    backgroundColor: '#4CAF50',
    padding: 12,
    borderRadius: 8,
    marginBottom: 8,
  },
  irrigationButton: {
    backgroundColor: '#2196F3',
  },
  pestButton: {
    backgroundColor: '#FF9800',
  },
  generalButton: {
    backgroundColor: '#9C27B0',
  },
  buttonText: {
    color: 'white',
    textAlign: 'center',
    fontWeight: '600',
  },
  farmerInfo: {
    marginTop: 12,
    padding: 12,
    backgroundColor: '#e8f5e8',
    borderRadius: 8,
  },
  farmerName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#2e7d32',
  },
  farmerDetails: {
    fontSize: 12,
    color: '#666',
    marginTop: 2,
  },
  loadingContainer: {
    alignItems: 'center',
    padding: 20,
  },
  loadingText: {
    marginTop: 10,
    color: '#666',
    fontStyle: 'italic',
  },
  recommendation: {
    backgroundColor: '#f8f9fa',
    padding: 12,
    borderRadius: 8,
    marginBottom: 12,
    borderLeftWidth: 4,
    borderLeftColor: '#4CAF50',
  },
  recHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 8,
  },
  recEmoji: {
    fontSize: 20,
    marginRight: 8,
  },
  recHeaderText: {
    flex: 1,
  },
  recTitle: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#333',
  },
  recDomain: {
    fontSize: 10,
    color: '#666',
    textTransform: 'uppercase',
  },
  priorityBadge: {
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 4,
  },
  priorityText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  recContent: {
    marginTop: 8,
  },
  recMessage: {
    fontSize: 13,
    color: '#444',
    lineHeight: 18,
    marginBottom: 8,
  },
  recMetrics: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 8,
  },
  metric: {
    fontSize: 11,
    color: '#666',
    backgroundColor: '#e3f2fd',
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 4,
  },
  actionsContainer: {
    marginTop: 8,
  },
  actionsTitle: {
    fontSize: 12,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 4,
  },
  actionItem: {
    fontSize: 11,
    color: '#555',
    marginLeft: 8,
    marginBottom: 2,
  },
});

export default FarmAITestScreen;
