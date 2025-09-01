// FarmerApp_frontend/components/ChatBotScreen.js - EARTH-MEETS-TECH DESIGN
import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  SafeAreaView,
  KeyboardAvoidingView,
  Platform,
  Alert,
  Animated
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { FarmAIClient } from '../api/FarmAIClient';
import { COLORS, GRADIENTS, TYPOGRAPHY, SPACING, HAPTIC_FEEDBACK, SHADOWS } from '../theme/AgriculturalTheme';

const ChatBotScreen = ({ navigation, route }) => {
  const { farmer, userInfo, contextAdvice } = route.params;
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const scrollViewRef = useRef();
  const fadeAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    // Entry animation
    Animated.timing(fadeAnim, {
      toValue: 1,
      duration: 600,
      useNativeDriver: true,
    }).start();

    // Initialize with agricultural welcome
    const welcomeMessage = {
      id: Date.now(),
      text: `🌾 Hello ${farmer?.name || userInfo?.userName || 'Farmer'}! I'm your FarmAI agricultural assistant.\n\nI have deep knowledge of farming practices, crop management, soil health, pest control, and agricultural technology.\n\n${contextAdvice ? `I see you'd like to know more about: "${contextAdvice.title}"\n\nWhat specific aspect would you like me to explain?` : 'How can I help you with your farming operations today?'}`,
      isBot: true,
      timestamp: new Date(),
      type: 'welcome'
    };
    setMessages([welcomeMessage]);
  }, []);

  const generateAgriculturalResponse = async (question, context = null) => {
    const farmerContext = {
      name: farmer?.name || userInfo?.userName || 'Farmer',
      crop: farmer?.farm_details?.primary_crop || 'your crop',
      farmSize: farmer?.farm_details?.total_land_ha || 'your farm',
      location: farmer?.location?.state || 'your region',
      experience: farmer?.farm_details?.farming_experience_years || 'your experience level'
    };

    // Agricultural knowledge base responses
    const responseLibrary = {
      irrigation: [
        `For ${farmerContext.crop} cultivation in ${farmerContext.location}, proper irrigation timing is crucial. Based on your ${farmerContext.farmSize}ha farm, I recommend implementing a soil moisture monitoring system.\n\nKey principles:\n• Monitor soil moisture at root depth (6-8 inches for most crops)\n• Irrigate when moisture drops to 50-60% of field capacity\n• Apply water slowly to ensure deep penetration\n• Consider drip irrigation for water efficiency\n\nFor your specific crop stage, maintain consistent moisture during critical growth periods.`,
        
        `${farmerContext.name}, water management for ${farmerContext.crop} requires understanding your soil type and local climate patterns in ${farmerContext.location}.\n\nOptimal irrigation strategy:\n• Early morning irrigation (5-7 AM) reduces evaporation\n• Deep, less frequent watering encourages root development\n• Mulching around plants retains soil moisture\n• Install tensiometers for precise moisture measurement\n\nYour ${farmerContext.farmSize}ha farm would benefit from zone-based irrigation scheduling.`,
        
        `Agricultural water management combines science with local knowledge. For ${farmerContext.crop} in ${farmerContext.location}, consider these factors:\n\n🌱 Growth stage water requirements\n🌤️ Weather forecast integration\n💧 Soil water holding capacity\n📊 Evapotranspiration rates\n\nWith your farming experience, you understand that consistent moisture stress during flowering can reduce yields by 20-40%. Would you like specific recommendations for your current crop stage?`
      ],
      
      pest: [
        `Integrated Pest Management (IPM) for ${farmerContext.crop} in ${farmerContext.location} involves multiple strategies:\n\n🔍 **Monitoring**: Regular field scouting (2-3 times weekly)\n🌱 **Prevention**: Crop rotation, resistant varieties\n🐛 **Biological Control**: Beneficial insects, natural predators\n🧪 **Chemical Control**: Targeted, least-toxic options when necessary\n\nFor your ${farmerContext.farmSize}ha farm, establish monitoring protocols and economic thresholds before applying treatments.`,
        
        `${farmerContext.name}, pest management in ${farmerContext.location} requires understanding local pest cycles and natural enemy populations.\n\n**Preventive measures for ${farmerContext.crop}:**\n• Crop rotation disrupts pest life cycles\n• Border crops can trap pests\n• Maintain field sanitation\n• Monitor beneficial insect populations\n\n**Early intervention strategies:**\n• Pheromone traps for monitoring\n• Biological pesticides (Bt, NPV)\n• Botanical insecticides (neem, pyrethrum)\n\nWould you like specific pest identification guides for your region?`,
        
        `Effective pest control balances environmental protection with crop productivity. For ${farmerContext.crop}, I recommend:\n\n📈 **Economic thresholds**: Treat only when pest populations exceed damage thresholds\n🎯 **Targeted application**: Precise timing and placement\n🔄 **Resistance management**: Rotate chemical classes\n🌿 **Habitat management**: Preserve natural enemy refuges\n\nYour experience level suggests you understand the importance of sustainable practices. What specific pest challenges are you facing?`
      ],
      
      crop_health: [
        `Crop health management for ${farmerContext.crop} involves comprehensive plant nutrition and stress monitoring:\n\n🌱 **Nutrient Management**:\n• Soil testing every 2-3 years\n• Balanced NPK based on crop requirements\n• Micronutrient supplementation\n• Organic matter incorporation\n\n📊 **Health Indicators**:\n• Leaf color and texture\n• Growth rate and uniformity\n• Root development\n• Stress symptoms identification\n\nFor your ${farmerContext.farmSize}ha farm, implement regular plant tissue testing during critical growth stages.`,
        
        `${farmerContext.name}, maintaining optimal ${farmerContext.crop} health in ${farmerContext.location} requires understanding local growing conditions:\n\n🌡️ **Environmental Factors**:\n• Temperature stress management\n• Humidity control in dense canopies\n• Wind protection strategies\n• Light penetration optimization\n\n💧 **Water Relations**:\n• Proper drainage systems\n• Irrigation scheduling\n• Mulching practices\n• Moisture stress indicators\n\nYour farming experience is valuable - what specific health issues have you observed in your current crop?`,
        
        `Holistic crop health combines nutrition, environment, and genetics. For ${farmerContext.crop}, focus on:\n\n🧬 **Variety Selection**: Climate-adapted, disease-resistant varieties\n🌱 **Soil Health**: Living soil with beneficial microorganisms\n⚖️ **Balanced Nutrition**: Avoid excess nitrogen that promotes disease\n🛡️ **Preventive Care**: Regular monitoring and early intervention\n\nWith your ${farmerContext.farmSize}ha operation, systematic record-keeping helps identify patterns and optimize management decisions.`
      ],
      
      general: [
        `Agricultural success depends on integrated farm management. For your ${farmerContext.crop} operation in ${farmerContext.location}, consider these key areas:\n\n🌾 **Crop Production**: Variety selection, planting timing, cultural practices\n💧 **Resource Management**: Water, nutrients, energy efficiency\n🛡️ **Risk Management**: Weather, pests, market volatility\n📊 **Technology Integration**: Precision agriculture, data management\n\nYour ${farmerContext.farmSize}ha farm scale allows for detailed management attention. What aspect would you like to explore deeper?`,
        
        `${farmerContext.name}, sustainable farming practices enhance long-term productivity while protecting environmental resources:\n\n♻️ **Sustainability Principles**:\n• Soil health improvement\n• Biodiversity conservation\n• Water conservation\n• Carbon footprint reduction\n\n📈 **Economic Viability**:\n• Input cost optimization\n• Yield stability and quality\n• Market diversification\n• Value-added opportunities\n\nWith your experience in ${farmerContext.location}, you understand the importance of adapting practices to local conditions.`,
        
        `Modern agriculture combines traditional wisdom with technological innovation. For ${farmerContext.crop} farming, this includes:\n\n📱 **Digital Tools**: Weather monitoring, soil sensors, drone mapping\n🧪 **Precision Inputs**: Variable-rate application, nutrient mapping\n🌱 **Biological Solutions**: Beneficial microbes, biostimulants\n📊 **Data-Driven Decisions**: Yield monitoring, economic analysis\n\nYour ${farmerContext.farmSize}ha operation is well-suited for precision management approaches. Would you like recommendations for specific technologies?`
      ]
    };

    // Determine response category
    const lowerQuestion = question.toLowerCase();
    let category = 'general';
    
    if (lowerQuestion.includes('water') || lowerQuestion.includes('irrigation') || lowerQuestion.includes('moisture')) {
      category = 'irrigation';
    } else if (lowerQuestion.includes('pest') || lowerQuestion.includes('insect') || lowerQuestion.includes('disease') || lowerQuestion.includes('bug')) {
      category = 'pest';
    } else if (lowerQuestion.includes('health') || lowerQuestion.includes('nutrition') || lowerQuestion.includes('fertilizer') || lowerQuestion.includes('growth')) {
      category = 'crop_health';
    }

    // Add context from specific advice
    if (context && context.domain) {
      if (context.domain.includes('irrigation')) category = 'irrigation';
      if (context.domain.includes('pest')) category = 'pest';
      if (context.domain.includes('crop_health')) category = 'crop_health';
    }

    let response = responseLibrary[category][Math.floor(Math.random() * responseLibrary[category].length)];

    // Add specific advice context
    if (context) {
      response += `\n\n**Regarding your specific recommendation**: "${context.title}"\n\n${context.detailed_guidance?.message || 'This recommendation is based on current analysis of your farm conditions.'}\n\nWould you like me to explain the technical details behind this recommendation?`;
    }

    // Add follow-up suggestions
    const followUps = [
      "\n\nWould you like more detailed guidance on this topic?",
      "\n\nShall I explain the scientific principles behind these recommendations?",
      "\n\nDo you have questions about implementing these practices on your farm?",
      "\n\nWould you like information about related agricultural technologies?"
    ];
    
    response += followUps[Math.floor(Math.random() * followUps.length)];

    return response;
  };

  const handleSendMessage = async () => {
    if (!inputText.trim()) return;

    HAPTIC_FEEDBACK.INFO();

    const userMessage = {
      id: Date.now(),
      text: inputText,
      isBot: false,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    setIsTyping(true);

    // Scroll to bottom
    setTimeout(() => {
      scrollViewRef.current?.scrollToEnd({ animated: true });
    }, 100);

    try {
      const response = await generateAgriculturalResponse(inputText, contextAdvice);
      
      // Simulate AI thinking time
      setTimeout(() => {
        const botMessage = {
          id: Date.now() + 1,
          text: response,
          isBot: true,
          timestamp: new Date(),
          type: 'response'
        };

        setMessages(prev => [...prev, botMessage]);
        setIsTyping(false);
        
        HAPTIC_FEEDBACK.SUCCESS();
        
        setTimeout(() => {
          scrollViewRef.current?.scrollToEnd({ animated: true });
        }, 100);
      }, 1200 + Math.random() * 800); // Realistic response time

    } catch (error) {
      setIsTyping(false);
      HAPTIC_FEEDBACK.WARNING();
      Alert.alert("Connection Issue", "I'm having trouble responding right now. Please check your connection and try again.");
    }
  };

  const handleQuickQuestion = (question) => {
    HAPTIC_FEEDBACK.INFO();
    setInputText(question);
  };

  const quickQuestions = [
    "How much water does my crop need?",
    "When should I harvest my crop?",
    "How to control pests naturally?",
    "Best fertilizer schedule for my crop?",
    "Weather impact on crop growth?",
    "Government agricultural schemes available?",
    "Soil health improvement methods?",
    "Market price trends for my crop?"
  ];

  return (
    <SafeAreaView style={styles.container}>
      {/* Agricultural Header */}
      <LinearGradient
        colors={GRADIENTS.PRIMARY}
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 1 }}
        style={styles.header}
      >
        <Animated.View style={[styles.headerContent, { opacity: fadeAnim }]}>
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
          <View style={styles.headerCenter}>
            <Text style={styles.title}>🤖 FarmAI Assistant</Text>
            <Text style={styles.subtitle}>Agricultural Intelligence Chat</Text>
          </View>
          <View style={styles.statusIndicator}>
            <View style={styles.statusDot} />
            <Text style={styles.statusText}>Online</Text>
          </View>
        </Animated.View>
      </LinearGradient>

      <KeyboardAvoidingView 
        style={styles.chatContainer}
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      >
        <ScrollView 
          ref={scrollViewRef}
          style={styles.messagesContainer}
          showsVerticalScrollIndicator={false}
          contentContainerStyle={{ paddingBottom: 20 }}
        >
          {messages.map((message) => (
            <Animated.View 
              key={message.id} 
              style={[
                styles.messageContainer, 
                message.isBot ? styles.botMessage : styles.userMessage,
                { opacity: fadeAnim }
              ]}
            >
              <View style={[
                styles.messageBubble,
                message.isBot ? styles.botBubble : styles.userBubble
              ]}>
                {message.isBot && (
                  <Text style={styles.botIcon}>🌾</Text>
                )}
                <Text style={[
                  styles.messageText,
                  message.isBot ? styles.botMessageText : styles.userMessageText
                ]}>
                  {message.text}
                </Text>
              </View>
              <Text style={[
                styles.timestamp,
                message.isBot ? styles.botTimestamp : styles.userTimestamp
              ]}>
                {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </Text>
            </Animated.View>
          ))}

          {isTyping && (
            <Animated.View style={[styles.messageContainer, styles.botMessage, { opacity: fadeAnim }]}>
              <View style={[styles.messageBubble, styles.botBubble, styles.typingBubble]}>
                <Text style={styles.botIcon}>🤖</Text>
                <Text style={styles.typingText}>FarmAI is analyzing...</Text>
              </View>
            </Animated.View>
          )}

          {/* Quick Questions */}
          {messages.length <= 1 && (
            <Animated.View style={[styles.quickQuestionsContainer, SHADOWS.light, { opacity: fadeAnim }]}>
              <Text style={styles.quickQuestionsTitle}>🌾 Popular Agricultural Questions:</Text>
              {quickQuestions.map((question, index) => (
                <TouchableOpacity
                  key={index}
                  style={styles.quickQuestionButton}
                  onPress={() => handleQuickQuestion(question)}
                  activeOpacity={0.8}
                >
                  <Text style={styles.quickQuestionText}>{question}</Text>
                </TouchableOpacity>
              ))}
            </Animated.View>
          )}
        </ScrollView>

        {/* Input Section */}
        <View style={[styles.inputContainer, SHADOWS.light]}>
          <TextInput
            style={styles.textInput}
            value={inputText}
            onChangeText={setInputText}
            placeholder={`Ask about ${farmer?.farm_details?.primary_crop || 'farming'}...`}
            placeholderTextColor={COLORS.stoneGray}
            multiline
            maxLength={500}
            textAlignVertical="top"
          />
          <TouchableOpacity 
            style={[
              styles.sendButton, 
              !inputText.trim() && styles.sendButtonDisabled
            ]}
            onPress={handleSendMessage}
            disabled={!inputText.trim() || isTyping}
            activeOpacity={0.8}
          >
            <LinearGradient
              colors={inputText.trim() ? GRADIENTS.SUCCESS : ['#E0E0E0', '#BDBDBD']}
              style={styles.sendButtonGradient}
            >
              <Text style={[
                styles.sendButtonText,
                !inputText.trim() && styles.sendButtonTextDisabled
              ]}>Send</Text>
            </LinearGradient>
          </TouchableOpacity>
        </View>
      </KeyboardAvoidingView>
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
  headerCenter: {
    flex: 1,
    alignItems: 'center',
  },
  title: {
    ...TYPOGRAPHY.h3,
    color: '#FFFFFF',
    fontWeight: '700',
  },
  subtitle: {
    ...TYPOGRAPHY.caption,
    color: 'rgba(255,255,255,0.8)',
    marginTop: 2,
  },
  statusIndicator: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(255,255,255,0.15)',
    paddingHorizontal: SPACING.sm,
    paddingVertical: SPACING.xs,
    borderRadius: 8,
  },
  statusDot: {
    width: 6,
    height: 6,
    borderRadius: 3,
    backgroundColor: COLORS.forestGreen,
    marginRight: SPACING.xs,
  },
  statusText: {
    color: '#FFFFFF',
    fontSize: 11,
    fontWeight: '500',
  },
  chatContainer: {
    flex: 1,
  },
  messagesContainer: {
    flex: 1,
    paddingHorizontal: SPACING.lg,
    paddingTop: SPACING.md,
  },
  messageContainer: {
    marginBottom: SPACING.lg,
    maxWidth: '85%',
  },
  botMessage: {
    alignSelf: 'flex-start',
  },
  userMessage: {
    alignSelf: 'flex-end',
  },
  messageBubble: {
    borderRadius: 16,
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.md,
  },
  botBubble: {
    backgroundColor: COLORS.fieldBeige,
    borderBottomLeftRadius: 4,
    borderWidth: 1,
    borderColor: '#E0E0E0',
  },
  userBubble: {
    backgroundColor: COLORS.soilBrown,
    borderBottomRightRadius: 4,
  },
  typingBubble: {
    backgroundColor: '#F0F0F0',
  },
  botIcon: {
    fontSize: 16,
    marginBottom: SPACING.xs,
  },
  messageText: {
    ...TYPOGRAPHY.body,
    lineHeight: 22,
  },
  botMessageText: {
    color: COLORS.charcoalGray,
  },
  userMessageText: {
    color: '#FFFFFF',
  },
  typingText: {
    color: COLORS.stoneGray,
    ...TYPOGRAPHY.caption,
    fontStyle: 'italic',
  },
  timestamp: {
    ...TYPOGRAPHY.caption,
    fontSize: 11,
    marginTop: SPACING.xs,
    marginHorizontal: SPACING.md,
  },
  botTimestamp: {
    color: COLORS.stoneGray,
  },
  userTimestamp: {
    color: COLORS.stoneGray,
    textAlign: 'right',
  },
  quickQuestionsContainer: {
    backgroundColor: '#FFFFFF',
    marginTop: SPACING.lg,
    padding: SPACING.lg,
    borderRadius: 16,
  },
  quickQuestionsTitle: {
    ...TYPOGRAPHY.body,
    color: COLORS.charcoalGray,
    fontWeight: '600',
    marginBottom: SPACING.md,
  },
  quickQuestionButton: {
    backgroundColor: COLORS.fieldBeige,
    padding: SPACING.md,
    borderRadius: 8,
    marginBottom: SPACING.sm,
    borderLeftWidth: 3,
    borderLeftColor: COLORS.soilBrown,
  },
  quickQuestionText: {
    color: COLORS.charcoalGray,
    ...TYPOGRAPHY.caption,
    lineHeight: 16,
  },
  inputContainer: {
    flexDirection: 'row',
    paddingHorizontal: SPACING.lg,
    paddingVertical: SPACING.md,
    backgroundColor: '#FFFFFF',
    alignItems: 'flex-end',
    borderTopWidth: 1,
    borderTopColor: '#E0E0E0',
  },
  textInput: {
    flex: 1,
    borderWidth: 1,
    borderColor: '#E0E0E0',
    borderRadius: 12,
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.md,
    marginRight: SPACING.md,
    maxHeight: 100,
    ...TYPOGRAPHY.body,
    backgroundColor: COLORS.fieldBeige,
    color: COLORS.charcoalGray,
  },
  sendButton: {
    borderRadius: 12,
    overflow: 'hidden',
  },
  sendButtonGradient: {
    paddingHorizontal: SPACING.lg,
    paddingVertical: SPACING.md,
    alignItems: 'center',
    justifyContent: 'center',
    minHeight: 44, // Farmer-friendly touch target
  },
  sendButtonText: {
    color: '#FFFFFF',
    ...TYPOGRAPHY.caption,
    fontWeight: '600',
  },
  sendButtonDisabled: {
    opacity: 0.5,
  },
  sendButtonTextDisabled: {
    color: COLORS.stoneGray,
  },
});

export default ChatBotScreen;
