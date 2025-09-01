// FarmerApp_frontend/components/AllAdvicesScreen.js - EARTH-MEETS-TECH DESIGN
import React, { useState, useRef, useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  SafeAreaView,
  Animated
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { COLORS, GRADIENTS, TYPOGRAPHY, SPACING, HAPTIC_FEEDBACK, SHADOWS } from '../theme/AgriculturalTheme';

const AllAdvicesScreen = ({ navigation, route }) => {
  const { recommendations, farmer, userInfo } = route.params;
  const [expandedItems, setExpandedItems] = useState({});
  const fadeAnim = useRef(new Animated.Value(0)).current;
  const slideAnim = useRef(new Animated.Value(30)).current;

  useEffect(() => {
    Animated.parallel([
      Animated.timing(fadeAnim, {
        toValue: 1,
        duration: 600,
        useNativeDriver: true,
      }),
      Animated.timing(slideAnim, {
        toValue: 0,
        duration: 500,
        useNativeDriver: true,
      })
    ]).start();
  }, []);

  const toggleExpanded = (recommendationId) => {
    HAPTIC_FEEDBACK.INFO();
    setExpandedItems(prev => ({
      ...prev,
      [recommendationId]: !prev[recommendationId]
    }));
  };

  const handleAskAboutAdvice = (advice) => {
    HAPTIC_FEEDBACK.INFO();
    navigation.navigate('ChatBot', {
      farmer: farmer,
      userInfo: userInfo,
      contextAdvice: advice
    });
  };

  const getPriorityStyles = (priority) => {
    switch (priority) {
      case 'URGENT': return { colors: GRADIENTS.DANGER, icon: '🔴', bgColor: '#FFEBEE' };
      case 'HIGH': return { colors: GRADIENTS.WARNING, icon: '🟡', bgColor: '#FFF8E1' };  
      case 'MEDIUM': return { colors: GRADIENTS.WEATHER, icon: '🔵', bgColor: '#E3F2FD' };
      default: return { colors: GRADIENTS.SUCCESS, icon: '🟢', bgColor: '#E8F5E8' };
    }
  };

  const getDomainIcon = (domain) => {
    switch (domain) {
      case 'irrigation': return '💧';
      case 'pest_control': return '🛡️';
      case 'crop_health': return '🌱';
      case 'market_advice': return '📊';
      case 'government_schemes': return '🏛️';
      default: return '🌾';
    }
  };

  // Sort recommendations by priority
  const sortedRecommendations = [...recommendations].sort((a, b) => {
    const priorityOrder = { 'URGENT': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1, 'INFO': 0 };
    return priorityOrder[b.priority] - priorityOrder[a.priority];
  });

  return (
    <SafeAreaView style={styles.container}>
      {/* Agricultural Header */}
      <LinearGradient
        colors={GRADIENTS.PRIMARY}
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 1 }}
        style={styles.header}
      >
        <Animated.View 
          style={[
            styles.headerContent,
            { 
              opacity: fadeAnim,
              transform: [{ translateY: slideAnim }]
            }
          ]}
        >
          <TouchableOpacity 
            style={styles.backButton}
            onPress={() => {
              HAPTIC_FEEDBACK.INFO();
              navigation.goBack();
            }}
            activeOpacity={0.8}
          >
            <Text style={styles.backButtonText}>← Back</Text>
          </TouchableOpacity>
          <Text style={styles.title}>📋 Farm Recommendations</Text>
          <TouchableOpacity 
            style={styles.chatButton}
            onPress={() => navigation.navigate('ChatBot', { farmer, userInfo })}
            activeOpacity={0.8}
          >
            <Text style={styles.chatButtonText}>💬 Chat</Text>
          </TouchableOpacity>
        </Animated.View>
      </LinearGradient>

      <ScrollView style={styles.content} showsVerticalScrollIndicator={false}>
        {/* Summary Card */}
        <Animated.View 
          style={[
            styles.summaryCard, 
            SHADOWS.light,
            { 
              opacity: fadeAnim,
              transform: [{ translateY: slideAnim }]
            }
          ]}
        >
          <Text style={styles.summaryTitle}>🎯 Your Agricultural Intelligence</Text>
          <Text style={styles.summaryText}>
            {recommendations.length} personalized recommendations generated for {farmer?.name || 'your farm'}
          </Text>
          <View style={styles.summaryStats}>
            <View style={styles.statItem}>
              <Text style={styles.statNumber}>{recommendations.filter(r => r.priority === 'URGENT').length}</Text>
              <Text style={styles.statLabel}>Urgent</Text>
            </View>
            <View style={styles.statItem}>
              <Text style={styles.statNumber}>{recommendations.filter(r => r.priority === 'HIGH').length}</Text>
              <Text style={styles.statLabel}>High</Text>
            </View>
            <View style={styles.statItem}>
              <Text style={styles.statNumber}>{recommendations.filter(r => r.priority === 'MEDIUM').length}</Text>
              <Text style={styles.statLabel}>Medium</Text>
            </View>
          </View>
        </Animated.View>

        {/* Recommendations List */}
        {sortedRecommendations.map((advice, index) => {
          const priorityStyle = getPriorityStyles(advice.priority);
          const isExpanded = expandedItems[advice.recommendation_id || index];
          
          return (
            <Animated.View 
              key={advice.recommendation_id || index} 
              style={[
                styles.adviceCard, 
                SHADOWS.light,
                { backgroundColor: priorityStyle.bgColor },
                { 
                  opacity: fadeAnim,
                  transform: [{ translateY: slideAnim }]
                }
              ]}
            >
              {/* Priority Header */}
              <LinearGradient
                colors={priorityStyle.colors}
                start={{ x: 0, y: 0 }}
                end={{ x: 1, y: 0 }}
                style={styles.adviceHeaderGradient}
              >
                <View style={styles.adviceHeader}>
                  <Text style={styles.priorityIcon}>{priorityStyle.icon}</Text>
                  <View style={styles.adviceHeaderText}>
                    <Text style={styles.advicePriority}>{advice.priority} PRIORITY</Text>
                    <Text style={styles.adviceDomain}>
                      {advice.domain.replace('_', ' ').toUpperCase()}
                    </Text>
                  </View>
                </View>
              </LinearGradient>

              {/* Main Content */}
              <View style={styles.adviceContent}>
                <View style={styles.adviceMainRow}>
                  <Text style={styles.adviceIcon}>{getDomainIcon(advice.domain)}</Text>
                  <Text style={styles.adviceTitle}>{advice.title}</Text>
                </View>

                <Text style={styles.adviceMessage}>
                  {advice.detailed_guidance?.message || 'Agricultural guidance tailored for your farm'}
                </Text>

                {/* AI Personalization Badge */}
                {advice.personalization_factors && (
                  <View style={styles.personalizationBadge}>
                    <Text style={styles.personalizationIcon}>🧠</Text>
                    <Text style={styles.personalizationText}>
                      AI Personalized: {advice.personalization_factors[0]?.replace('👨‍🌾 Farmer: ', '') || 'Your conditions'}
                    </Text>
                  </View>
                )}

                {/* Action Buttons */}
                <View style={styles.buttonRow}>
                  <TouchableOpacity 
                    style={styles.askButton}
                    onPress={() => handleAskAboutAdvice(advice)}
                    activeOpacity={0.8}
                  >
                    <Text style={styles.askButtonText}>💬 Ask AI</Text>
                  </TouchableOpacity>

                  <TouchableOpacity 
                    style={styles.expandButton}
                    onPress={() => toggleExpanded(advice.recommendation_id || index)}
                    activeOpacity={0.8}
                  >
                    <Text style={styles.expandButtonText}>
                      {isExpanded ? '▲ Hide Details' : '▼ Show Details'}
                    </Text>
                  </TouchableOpacity>
                </View>

                {/* Expanded Details */}
                {isExpanded && (
                  <Animated.View style={styles.expandedSection}>
                    {/* Metrics */}
                    <View style={styles.metricsGrid}>
                      <View style={styles.metricCard}>
                        <Text style={styles.metricLabel}>🎯 Confidence</Text>
                        <Text style={styles.metricValue}>{Math.round(advice.confidence * 100)}%</Text>
                      </View>
                      <View style={styles.metricCard}>
                        <Text style={styles.metricLabel}>📈 Impact</Text>
                        <Text style={styles.metricValue}>{advice.estimated_impact}</Text>
                      </View>
                    </View>

                    {/* Personalization Factors */}
                    {advice.personalization_factors && (
                      <View style={styles.factorsSection}>
                        <Text style={styles.sectionTitle}>🎯 Personalized for You:</Text>
                        {advice.personalization_factors.slice(0, 4).map((factor, idx) => (
                          <View key={idx} style={styles.factorRow}>
                            <Text style={styles.factorBullet}>●</Text>
                            <Text style={styles.factorText}>{factor}</Text>
                          </View>
                        ))}
                      </View>
                    )}

                    {/* Action Steps */}
                    {advice.detailed_guidance?.actions && (
                      <View style={styles.actionsSection}>
                        <Text style={styles.sectionTitle}>📋 Action Steps:</Text>
                        {advice.detailed_guidance.actions.map((action, idx) => (
                          <View key={idx} style={styles.actionRow}>
                            <View style={styles.actionNumber}>
                              <Text style={styles.actionNumberText}>{idx + 1}</Text>
                            </View>
                            <Text style={styles.actionText}>{action}</Text>
                          </View>
                        ))}
                      </View>
                    )}

                    {/* Technical Details */}
                    {advice.detailed_guidance?.personalized_details && (
                      <View style={styles.technicalSection}>
                        <Text style={styles.sectionTitle}>🔧 Technical Details:</Text>
                        <View style={styles.technicalGrid}>
                          {Object.entries(advice.detailed_guidance.personalized_details).map(([key, value]) => (
                            <View key={key} style={styles.technicalRow}>
                              <Text style={styles.technicalKey}>{key.replace(/_/g, ' ')}:</Text>
                              <Text style={styles.technicalValue}>{value}</Text>
                            </View>
                          ))}
                        </View>
                      </View>
                    )}

                    {/* Timing */}
                    <View style={styles.timingSection}>
                      <Text style={styles.sectionTitle}>⏰ Timing Information:</Text>
                      <Text style={styles.timingText}>
                        Generated: {new Date(advice.generated_at).toLocaleString()}
                      </Text>
                      {advice.expires_at && (
                        <Text style={styles.timingText}>
                          Valid until: {new Date(advice.expires_at).toLocaleString()}
                        </Text>
                      )}
                    </View>
                  </Animated.View>
                )}
              </View>
            </Animated.View>
          );
        })}

        {/* Footer */}
        <View style={styles.footer}>
          <Text style={styles.footerText}>
            🌾 All recommendations powered by FarmAI's agricultural intelligence
          </Text>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.clayWhite,
  },
  header: {
    paddingBottom: SPACING.lg,
    borderBottomLeftRadius: 20,
    borderBottomRightRadius: 20,
  },
  headerContent: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: SPACING.lg,
    paddingHorizontal: SPACING.lg,
  },
  backButton: {
    backgroundColor: 'rgba(255,255,255,0.15)',
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.sm,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.2)',
  },
  backButtonText: {
    color: '#FFFFFF',
    ...TYPOGRAPHY.caption,
    fontWeight: '600',
  },
  title: {
    ...TYPOGRAPHY.h2,
    color: '#FFFFFF',
    fontWeight: '700',
  },
  chatButton: {
    backgroundColor: 'rgba(255,255,255,0.15)',
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.sm,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: 'rgba(255,255,255,0.2)',
  },
  chatButtonText: {
    color: '#FFFFFF',
    ...TYPOGRAPHY.caption,
    fontWeight: '600',
  },
  content: {
    flex: 1,
  },
  summaryCard: {
    backgroundColor: '#FFFFFF',
    margin: SPACING.lg,
    marginTop: SPACING.md,
    padding: SPACING.lg,
    borderRadius: 16,
  },
  summaryTitle: {
    ...TYPOGRAPHY.h3,
    color: COLORS.charcoalGray,
    marginBottom: SPACING.sm,
  },
  summaryText: {
    ...TYPOGRAPHY.body,
    color: COLORS.stoneGray,
    marginBottom: SPACING.lg,
  },
  summaryStats: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  statItem: {
    alignItems: 'center',
  },
  statNumber: {
    ...TYPOGRAPHY.h2,
    color: COLORS.soilBrown,
    fontWeight: '700',
  },
  statLabel: {
    ...TYPOGRAPHY.caption,
    color: COLORS.stoneGray,
    marginTop: SPACING.xs,
  },
  adviceCard: {
    marginHorizontal: SPACING.lg,
    marginBottom: SPACING.md,
    borderRadius: 16,
    overflow: 'hidden',
  },
  adviceHeaderGradient: {
    paddingVertical: SPACING.md,
    paddingHorizontal: SPACING.lg,
  },
  adviceHeader: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  priorityIcon: {
    fontSize: 16,
    marginRight: SPACING.sm,
  },
  adviceHeaderText: {
    flex: 1,
  },
  advicePriority: {
    color: '#FFFFFF',
    ...TYPOGRAPHY.caption,
    fontWeight: '700',
    letterSpacing: 0.5,
  },
  adviceDomain: {
    color: 'rgba(255,255,255,0.8)',
    fontSize: 11,
    marginTop: 2,
  },
  adviceContent: {
    padding: SPACING.lg,
    backgroundColor: '#FFFFFF',
  },
  adviceMainRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: SPACING.md,
  },
  adviceIcon: {
    fontSize: 24,
    marginRight: SPACING.md,
  },
  adviceTitle: {
    ...TYPOGRAPHY.h3,
    color: COLORS.charcoalGray,
    flex: 1,
    lineHeight: 24,
  },
  adviceMessage: {
    ...TYPOGRAPHY.body,
    color: COLORS.stoneGray,
    lineHeight: 22,
    marginBottom: SPACING.lg,
  },
  personalizationBadge: {
    backgroundColor: COLORS.fieldBeige,
    padding: SPACING.md,
    borderRadius: 8,
    borderLeftWidth: 3,
    borderLeftColor: COLORS.soilBrown,
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: SPACING.lg,
  },
  personalizationIcon: {
    fontSize: 14,
    marginRight: SPACING.sm,
  },
  personalizationText: {
    ...TYPOGRAPHY.caption,
    color: COLORS.charcoalGray,
    flex: 1,
  },
  buttonRow: {
    flexDirection: 'row',
    gap: SPACING.md,
  },
  askButton: {
    backgroundColor: COLORS.skyBlue,
    paddingVertical: SPACING.md,
    paddingHorizontal: SPACING.lg,
    borderRadius: 8,
    flex: 1,
    alignItems: 'center',
  },
  askButtonText: {
    color: '#FFFFFF',
    ...TYPOGRAPHY.caption,
    fontWeight: '600',
  },
  expandButton: {
    backgroundColor: COLORS.fieldBeige,
    paddingVertical: SPACING.md,
    paddingHorizontal: SPACING.lg,
    borderRadius: 8,
    flex: 1,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#E0E0E0',
  },
  expandButtonText: {
    color: COLORS.charcoalGray,
    ...TYPOGRAPHY.caption,
    fontWeight: '500',
  },
  expandedSection: {
    marginTop: SPACING.lg,
    paddingTop: SPACING.lg,
    borderTopWidth: 1,
    borderTopColor: '#E0E0E0',
  },
  metricsGrid: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginBottom: SPACING.lg,
  },
  metricCard: {
    backgroundColor: COLORS.fieldBeige,
    padding: SPACING.md,
    borderRadius: 8,
    alignItems: 'center',
    minWidth: 100,
  },
  metricLabel: {
    ...TYPOGRAPHY.caption,
    color: COLORS.stoneGray,
    marginBottom: SPACING.xs,
  },
  metricValue: {
    ...TYPOGRAPHY.body,
    color: COLORS.charcoalGray,
    fontWeight: '600',
  },
  factorsSection: {
    backgroundColor: '#E8F5E8',
    padding: SPACING.md,
    borderRadius: 8,
    marginBottom: SPACING.md,
  },
  sectionTitle: {
    ...TYPOGRAPHY.caption,
    color: COLORS.charcoalGray,
    fontWeight: '600',
    marginBottom: SPACING.sm,
  },
  factorRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    marginBottom: SPACING.xs,
  },
  factorBullet: {
    color: COLORS.forestGreen,
    marginRight: SPACING.sm,
    marginTop: 2,
  },
  factorText: {
    ...TYPOGRAPHY.caption,
    color: COLORS.charcoalGray,
    flex: 1,
    lineHeight: 16,
  },
  actionsSection: {
    backgroundColor: '#FFF8E1',
    padding: SPACING.md,
    borderRadius: 8,
    marginBottom: SPACING.md,
  },
  actionRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    marginBottom: SPACING.sm,
  },
  actionNumber: {
    backgroundColor: COLORS.wheatGold,
    width: 20,
    height: 20,
    borderRadius: 10,
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: SPACING.sm,
    marginTop: 2,
  },
  actionNumberText: {
    color: COLORS.charcoalGray,
    fontSize: 12,
    fontWeight: '700',
  },
  actionText: {
    ...TYPOGRAPHY.caption,
    color: COLORS.charcoalGray,
    flex: 1,
    lineHeight: 18,
  },
  technicalSection: {
    backgroundColor: '#E3F2FD',
    padding: SPACING.md,
    borderRadius: 8,
    marginBottom: SPACING.md,
  },
  technicalGrid: {
    gap: SPACING.xs,
  },
  technicalRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  technicalKey: {
    ...TYPOGRAPHY.caption,
    color: COLORS.stoneGray,
    textTransform: 'capitalize',
    flex: 1,
  },
  technicalValue: {
    ...TYPOGRAPHY.caption,
    color: COLORS.charcoalGray,
    fontWeight: '600',
    textAlign: 'right',
  },
  timingSection: {
    backgroundColor: COLORS.fieldBeige,
    padding: SPACING.md,
    borderRadius: 8,
  },
  timingText: {
    ...TYPOGRAPHY.caption,
    color: COLORS.stoneGray,
    marginBottom: SPACING.xs,
  },
  footer: {
    padding: SPACING.xl,
    alignItems: 'center',
  },
  footerText: {
    ...TYPOGRAPHY.caption,
    color: COLORS.stoneGray,
    textAlign: 'center',
  },
});

export default AllAdvicesScreen;
