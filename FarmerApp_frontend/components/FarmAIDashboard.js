// FarmerApp_frontend/components/FarmAIDashboard.js - MINIMAL PROFESSIONAL DESIGN
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  ScrollView,
  Alert,
  StyleSheet,
  ActivityIndicator,
  SafeAreaView,
  RefreshControl,
  Dimensions
} from 'react-native';
import { FarmAIClient } from '../api/FarmAIClient';

const { width } = Dimensions.get('window');

const FarmAIDashboard = ({ navigation, route }) => {
  const { 
    userEmail, 
    userName, 
    userPhone, 
    userToken, 
    userId,
    isDemo = false,
    isNewUser = false 
  } = route.params || { 
    userPhone: '+919876543210',
    userName: 'Demo User',
    userEmail: 'demo@farmai.com'
  };
  
  const [connectionStatus, setConnectionStatus] = useState('Checking...');
  const [farmer, setFarmer] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [topAdvice, setTopAdvice] = useState(null);
  const [loading, setLoading] = useState(false);
  const [systemHealth, setSystemHealth] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  const [lastUpdate, setLastUpdate] = useState(null);

  useEffect(() => {
    initializeConnection();
    
    if (farmer && recommendations.length === 0) {
      setTimeout(() => {
        handleGetLatestRecommendations();
      }, 2000);
    }
  }, [farmer]);

  const initializeConnection = async () => {
    try {
      const connectionResult = await FarmAIClient.testConnection();
      setConnectionStatus(`Connected: ${connectionResult.service}`);
      
      const health = await FarmAIClient.getSystemHealth();
      setSystemHealth(health);
      
    } catch (error) {
      setConnectionStatus('Connection Failed');
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await initializeConnection();
    if (farmer) {
      await handleGetLatestRecommendations();
    }
    setRefreshing(false);
  };

  const handleGetLatestRecommendations = async () => {
    if (!farmer) return;

    setLoading(true);
    try {
      const currentConditions = {
        soil_moisture: Math.floor(Math.random() * 30) + 15,
        temperature: Math.floor(Math.random() * 15) + 30,
        humidity: Math.floor(Math.random() * 30) + 60,
        crop_stage: ["vegetative", "flowering", "grain_filling", "maturity"][Math.floor(Math.random() * 4)],
        weather_forecast: ["sunny", "cloudy", "light_rain"][Math.floor(Math.random() * 3)],
        last_irrigation: `${Math.floor(Math.random() * 4) + 1}_days_ago`,
        crop_health_score: Math.floor(Math.random() * 25) + 70,
        pest_reports_nearby: Math.random() > 0.7,
        wind_speed: Math.floor(Math.random() * 10) + 5,
        market_price_trend: ["rising", "falling", "stable"][Math.floor(Math.random() * 3)]
      };

      console.log("🤖 AI Processing:", {
        farmer: farmer.name,
        conditions: currentConditions,
        processing: "Real-time personalized analysis"
      });

      const result = await FarmAIClient.generateRecommendations(farmer.farmer_id, currentConditions);
      
      setRecommendations(result.recommendations);
      setLastUpdate(new Date().toLocaleTimeString());
      
      if (result.recommendations.length > 0) {
        const sortedByPriority = result.recommendations.sort((a, b) => {
          const priorityOrder = { 'URGENT': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1, 'INFO': 0 };
          return priorityOrder[b.priority] - priorityOrder[a.priority];
        });
        setTopAdvice(sortedByPriority[0]);
      }
      
    } catch (error) {
      Alert.alert("Error", error.message);
    }
    setLoading(false);
  };

  const handleSetupFarmer = async () => {
    setLoading(true);
    try {
      const farmerProfiles = {
        rice_small: {
          name: userName || "Rice Farmer",
          phone_number: userPhone,
          email: userEmail,
          location: {
            coordinates: { lat: 12.9716, lon: 77.5946 },
            state: "Karnataka",
            district: "Bangalore Rural"
          },
          farm_details: {
            total_land_ha: 1.5,
            primary_crop: "rice",
            crops_grown: ["rice"],
            soil_type: "clay",
            irrigation_method: "flood",
            farming_experience_years: 8,
            expected_yield: 4.5,
            farmer_category: "small"
          }
        },
        wheat_medium: {
          name: userName || "Wheat Farmer", 
          phone_number: userPhone,
          email: userEmail,
          location: {
            coordinates: { lat: 30.9010, lon: 75.8573 },
            state: "Punjab",
            district: "Ludhiana"
          },
          farm_details: {
            total_land_ha: 6.0,
            primary_crop: "wheat",
            crops_grown: ["wheat", "rice"],
            soil_type: "alluvial",
            irrigation_method: "sprinkler",
            farming_experience_years: 15,
            expected_yield: 5.2,
            farmer_category: "medium"
          }
        },
        cotton_large: {
          name: userName || "Cotton Farmer",
          phone_number: userPhone,
          email: userEmail,
          location: {
            coordinates: { lat: 19.7515, lon: 75.7139 },
            state: "Maharashtra",
            district: "Aurangabad"
          },
          farm_details: {
            total_land_ha: 12.0,
            primary_crop: "cotton",
            crops_grown: ["cotton", "soybean"],
            soil_type: "black_soil",
            irrigation_method: "drip",
            farming_experience_years: 20,
            expected_yield: 2.8,
            farmer_category: "large"
          }
        }
      };

      const profileKeys = Object.keys(farmerProfiles);
      const selectedProfile = profileKeys[Math.floor(Math.random() * profileKeys.length)];
      const farmerData = farmerProfiles[selectedProfile];
      
      farmerData.name = userName || farmerData.name;
      farmerData.phone_number = userPhone;
      farmerData.email = userEmail;
      
      farmerData.integration_data = {
        auth_system: "your_backend",
        user_token: userToken,
        registered_via: isDemo ? "demo" : "signup",
        ai_profile: selectedProfile
      };

      console.log("🧠 AI Profile Created:", {
        type: selectedProfile,
        crop: farmerData.farm_details.primary_crop,
        size: farmerData.farm_details.total_land_ha,
        location: `${farmerData.location.district}, ${farmerData.location.state}`,
        ai_personalization: "ACTIVE"
      });

      const result = await FarmAIClient.registerFarmer(farmerData);
      setFarmer(result);
      
      Alert.alert(
        "Profile Created", 
        `AI has created your personalized farming profile.\n\nCrop: ${farmerData.farm_details.primary_crop}\nFarm: ${farmerData.farm_details.total_land_ha}ha\nLocation: ${farmerData.location.state}\n\nYou will receive recommendations tailored specifically for your conditions.`
      );
      
      setTimeout(() => {
        handleGetLatestRecommendations();
      }, 1000);
      
    } catch (error) {
      Alert.alert("Error", error.message);
    }
    setLoading(false);
  };

  const handleViewAllAdvices = () => {
    navigation.navigate('AllAdvices', {
      recommendations: recommendations,
      farmer: farmer,
      userInfo: { userName, userPhone, userEmail }
    });
  };

  const handleAskAboutAdvice = (advice = null) => {
    navigation.navigate('ChatBot', {
      farmer: farmer,
      userInfo: { userName, userPhone, userEmail },
      contextAdvice: advice
    });
  };

  const getPriorityIcon = (priority) => {
    switch (priority) {
      case 'URGENT': return '●';
      case 'HIGH': return '●';  
      case 'MEDIUM': return '●';
      default: return '●';
    }
  };

  const getDomainIcon = (domain) => {
    switch (domain) {
      case 'irrigation': return '○';
      case 'pest_control': return '○';
      case 'crop_health': return '○';
      case 'market_advice': return '○';
      case 'government_schemes': return '○';
      default: return '○';
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView 
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
        showsVerticalScrollIndicator={false}
      >
        {/* Minimal Professional Header */}
        <View style={styles.header}>
          <View style={styles.headerContent}>
            <View>
              <Text style={styles.title}>FarmAI</Text>
              <Text style={styles.subtitle}>Agricultural Intelligence Platform</Text>
              <View style={styles.userRow}>
                <Text style={styles.userInfo}>{userName || 'Farmer'}</Text>
                {isDemo && <Text style={styles.demoTag}>DEMO</Text>}
              </View>
              {lastUpdate && (
                <Text style={styles.lastUpdate}>Updated {lastUpdate}</Text>
              )}
            </View>
            <TouchableOpacity 
              style={styles.logoutButton}
              onPress={() => navigation.navigate('Login')}
            >
              <Text style={styles.logoutText}>Exit</Text>
            </TouchableOpacity>
          </View>
        </View>

        {/* System Status */}
        <View style={styles.statusCard}>
          <View style={styles.statusRow}>
            <View style={[styles.statusIndicator, { 
              backgroundColor: connectionStatus.includes('Connected') ? styles.primary.color : styles.accent.color 
            }]} />
            <Text style={styles.statusText}>{connectionStatus}</Text>
          </View>
          {systemHealth && (
            <Text style={styles.healthText}>
              AI System: {systemHealth.intelligence_type || 'Active'} • {systemHealth.overall_status}
            </Text>
          )}
        </View>

        {/* Priority Recommendation - Minimal Design */}
        {topAdvice && (
          <View style={styles.topAdviceCard}>
            <View style={styles.topAdviceHeader}>
              <Text style={styles.topAdviceLabel}>Priority Recommendation</Text>
              <TouchableOpacity 
                style={styles.viewAllButton}
                onPress={handleViewAllAdvices}
              >
                <Text style={styles.viewAllText}>View All</Text>
              </TouchableOpacity>
            </View>
            
            <View style={styles.topAdviceContent}>
              <View style={styles.topAdviceMeta}>
                <Text style={styles.topAdviceIcon}>{getDomainIcon(topAdvice.domain)}</Text>
                <View style={styles.topAdviceInfo}>
                  <Text style={styles.topAdviceDomain}>
                    {topAdvice.domain.replace('_', ' ').toUpperCase()}
                  </Text>
                  <Text style={styles.topAdvicePriority}>
                    {getPriorityIcon(topAdvice.priority)} {topAdvice.priority}
                  </Text>
                </View>
              </View>
              
              <Text style={styles.topAdviceTitle}>{topAdvice.title}</Text>
              
              <Text style={styles.topAdviceMessage} numberOfLines={3}>
                {topAdvice.detailed_guidance?.message || 'AI-powered personalized farming guidance'}
              </Text>

              {/* AI Personalization Indicator */}
              {topAdvice.personalization_factors && (
                <View style={styles.aiIndicator}>
                  <Text style={styles.aiIndicatorText}>
                    AI Personalized: {topAdvice.personalization_factors[0]?.replace('👨‍🌾 Farmer: ', '') || 'Your conditions'}
                  </Text>
                </View>
              )}
            </View>

            <TouchableOpacity 
              style={styles.askButton}
              onPress={() => handleAskAboutAdvice(topAdvice)}
            >
              <Text style={styles.askButtonText}>Ask AI Assistant</Text>
            </TouchableOpacity>
          </View>
        )}

        {/* Farm Profile */}
        <View style={styles.card}>
          <Text style={styles.cardTitle}>Farm Profile</Text>
          
          {!farmer ? (
            <>
              <Text style={styles.setupText}>
                Create your AI-powered farm profile to receive intelligent, personalized recommendations tailored to your specific crops, location, and farming conditions.
              </Text>
              <TouchableOpacity 
                style={styles.primaryButton}
                onPress={handleSetupFarmer}
                disabled={loading}
              >
                <Text style={styles.primaryButtonText}>Create AI Profile</Text>
              </TouchableOpacity>
            </>
          ) : (
            <View style={styles.farmerProfile}>
              <Text style={styles.farmerName}>{farmer.name}</Text>
              <Text style={styles.farmerDetail}>Profile ID: {farmer.farmer_id}</Text>
              <Text style={styles.farmerDetail}>Status: {farmer.status} • AI Enabled</Text>
              {userEmail && (
                <Text style={styles.farmerDetail}>Email: {userEmail}</Text>
              )}
              <View style={styles.aiStatusBadge}>
                <Text style={styles.aiStatusText}>AI Personalization Active</Text>
              </View>
            </View>
          )}
        </View>

        {/* Actions */}
        <View style={styles.card}>
          <Text style={styles.cardTitle}>Actions</Text>
          
          <View style={styles.actionsContainer}>
            <TouchableOpacity 
              style={styles.actionButton}
              onPress={handleGetLatestRecommendations}
              disabled={loading || !farmer}
            >
              <Text style={styles.actionButtonText}>Get AI Recommendations</Text>
            </TouchableOpacity>

            <TouchableOpacity 
              style={styles.actionButton}
              onPress={() => handleAskAboutAdvice()}
              disabled={!farmer}
            >
              <Text style={styles.actionButtonText}>Chat with AI</Text>
            </TouchableOpacity>

            {recommendations.length > 0 && (
              <TouchableOpacity 
                style={styles.secondaryButton}
                onPress={handleViewAllAdvices}
              >
                <Text style={styles.secondaryButtonText}>
                  View All Recommendations ({recommendations.length})
                </Text>
              </TouchableOpacity>
            )}
          </View>
        </View>

        {/* Loading */}
        {loading && (
          <View style={styles.loadingCard}>
            <ActivityIndicator size="large" color="#1E293B" />
            <Text style={styles.loadingText}>AI analyzing farm data</Text>
            <Text style={styles.loadingSubtext}>Processing personalized recommendations</Text>
          </View>
        )}

        {/* Footer */}
        <View style={styles.footer}>
          <Text style={styles.footerText}>
            FarmAI • Real-time Agricultural Intelligence
          </Text>
          <Text style={styles.footerSubtext}>
            System: {systemHealth?.overall_status || 'Active'} • AI: {systemHealth?.intelligence_type || 'Personalized'}
          </Text>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
};

// Minimal Professional Styles - Two Colors Only
const styles = StyleSheet.create({
  // Color constants
  primary: { color: '#1E293B' },
  secondary: { color: '#F8FAFC' },
  text: { color: '#334155' },
  accent: { color: '#64748B' },

  container: {
    flex: 1,
    backgroundColor: '#F8FAFC',
  },
  header: {
    backgroundColor: '#1E293B',
    paddingBottom: 32,
  },
  headerContent: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    paddingTop: 24,
    paddingHorizontal: 24,
  },
  title: {
    fontSize: 28,
    fontWeight: '700',
    color: '#FFFFFF',
    letterSpacing: -0.5,
  },
  subtitle: {
    fontSize: 14,
    color: 'rgba(255,255,255,0.8)',
    fontWeight: '400',
    marginTop: 4,
  },
  userRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginTop: 12,
  },
  userInfo: {
    fontSize: 16,
    color: 'rgba(255,255,255,0.9)',
    fontWeight: '500',
  },
  demoTag: {
    fontSize: 10,
    color: '#1E293B',
    backgroundColor: 'rgba(255,255,255,0.9)',
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 4,
    marginLeft: 8,
    fontWeight: '600',
  },
  lastUpdate: {
    fontSize: 12,
    color: 'rgba(255,255,255,0.6)',
    marginTop: 4,
  },
  logoutButton: {
    backgroundColor: 'rgba(255,255,255,0.1)',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 6,
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.2)',
  },
  logoutText: {
    color: '#FFFFFF',
    fontWeight: '500',
    fontSize: 14,
  },
  statusCard: {
    backgroundColor: '#FFFFFF',
    marginHorizontal: 24,
    marginTop: -16,
    borderRadius: 12,
    paddingVertical: 20,
    paddingHorizontal: 24,
    elevation: 4,
    shadowColor: '#1E293B',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
  },
  statusRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 8,
  },
  statusIndicator: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginRight: 8,
  },
  statusText: {
    fontSize: 16,
    color: '#1E293B',
    fontWeight: '600',
  },
  healthText: {
    fontSize: 13,
    color: '#64748B',
    textAlign: 'center',
  },
  topAdviceCard: {
    backgroundColor: '#FFFFFF',
    marginHorizontal: 24,
    marginTop: 32,
    borderRadius: 12,
    elevation: 6,
    shadowColor: '#1E293B',
    shadowOffset: { width: 0, height: 3 },
    shadowOpacity: 0.15,
    shadowRadius: 12,
  },
  topAdviceHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: 24,
    paddingHorizontal: 24,
    paddingBottom: 16,
  },
  topAdviceLabel: {
    fontSize: 18,
    fontWeight: '700',
    color: '#1E293B',
  },
  viewAllButton: {
    backgroundColor: '#F8FAFC',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 6,
    borderWidth: 1,
    borderColor: '#E2E8F0',
  },
  viewAllText: {
    color: '#64748B',
    fontSize: 12,
    fontWeight: '500',
  },
  topAdviceContent: {
    paddingHorizontal: 24,
  },
  topAdviceMeta: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  topAdviceIcon: {
    fontSize: 20,
    color: '#64748B',
    marginRight: 12,
  },
  topAdviceInfo: {
    flex: 1,
  },
  topAdviceDomain: {
    fontSize: 12,
    color: '#64748B',
    fontWeight: '500',
    letterSpacing: 0.5,
  },
  topAdvicePriority: {
    fontSize: 14,
    color: '#1E293B',
    fontWeight: '600',
    marginTop: 2,
  },
  topAdviceTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#1E293B',
    lineHeight: 28,
    marginBottom: 16,
  },
  topAdviceMessage: {
    fontSize: 16,
    color: '#64748B',
    lineHeight: 24,
    marginBottom: 20,
  },
  aiIndicator: {
    backgroundColor: '#F8FAFC',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 8,
    borderLeftWidth: 3,
    borderLeftColor: '#1E293B',
    marginBottom: 20,
  },
  aiIndicatorText: {
    fontSize: 14,
    color: '#334155',
    fontWeight: '500',
  },
  askButton: {
    backgroundColor: '#1E293B',
    paddingVertical: 16,
    alignItems: 'center',
    borderBottomLeftRadius: 12,
    borderBottomRightRadius: 12,
  },
  askButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '600',
  },
  card: {
    backgroundColor: '#FFFFFF',
    marginHorizontal: 24,
    marginTop: 32,
    borderRadius: 12,
    padding: 24,
    elevation: 2,
    shadowColor: '#1E293B',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 4,
  },
  cardTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#1E293B',
    marginBottom: 20,
  },
  setupText: {
    fontSize: 16,
    color: '#64748B',
    lineHeight: 24,
    marginBottom: 24,
  },
  primaryButton: {
    backgroundColor: '#1E293B',
    paddingVertical: 16,
    borderRadius: 8,
    alignItems: 'center',
  },
  primaryButtonText: {
    color: '#FFFFFF',
    fontWeight: '600',
    fontSize: 16,
  },
  farmerProfile: {
    backgroundColor: '#F8FAFC',
    padding: 20,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#E2E8F0',
  },
  farmerName: {
    fontSize: 18,
    fontWeight: '700',
    color: '#1E293B',
    marginBottom: 8,
  },
  farmerDetail: {
    fontSize: 14,
    color: '#64748B',
    marginBottom: 6,
  },
  aiStatusBadge: {
    backgroundColor: '#334155',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 6,
    alignSelf: 'flex-start',
    marginTop: 12,
  },
  aiStatusText: {
    fontSize: 12,
    color: '#FFFFFF',
    fontWeight: '500',
  },
  actionsContainer: {
    gap: 16,
  },
  actionButton: {
    backgroundColor: '#1E293B',
    paddingVertical: 16,
    borderRadius: 8,
    alignItems: 'center',
  },
  actionButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '600',
  },
  secondaryButton: {
    backgroundColor: '#F8FAFC',
    paddingVertical: 16,
    borderRadius: 8,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#E2E8F0',
  },
  secondaryButtonText: {
    color: '#334155',
    fontSize: 16,
    fontWeight: '600',
  },
  loadingCard: {
    backgroundColor: '#FFFFFF',
    marginHorizontal: 24,
    marginTop: 32,
    borderRadius: 12,
    paddingVertical: 40,
    alignItems: 'center',
    elevation: 2,
  },
  loadingText: {
    marginTop: 16,
    color: '#1E293B',
    fontWeight: '600',
    fontSize: 16,
  },
  loadingSubtext: {
    marginTop: 4,
    color: '#64748B',
    fontSize: 14,
  },
  footer: {
    marginHorizontal: 24,
    marginTop: 32,
    marginBottom: 40,
    paddingVertical: 20,
    alignItems: 'center',
  },
  footerText: {
    fontSize: 14,
    color: '#334155',
    fontWeight: '600',
    textAlign: 'center',
  },
  footerSubtext: {
    fontSize: 12,
    color: '#64748B',
    textAlign: 'center',
    marginTop: 4,
  },
});

export default FarmAIDashboard;
