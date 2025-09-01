// FarmerApp_frontend/theme/AgriculturalTheme.js
import { Vibration } from 'react-native';

export const COLORS = {
  // Primary Earth Tones
  soilBrown: '#8D6E63',
  wheatGold: '#FFD54F', 
  forestGreen: '#388E3C',
  skyBlue: '#64B5F6',
  sunsetOrange: '#FF8A65',
  
  // Neutral Foundation
  fieldBeige: '#F5F5DC',
  clayWhite: '#FAF9F6',
  charcoalGray: '#37474F',
  stoneGray: '#BDBDBD',
  
  // Status Colors
  success: '#4CAF50',
  warning: '#FFD54F',
  danger: '#FF8A65',
  info: '#64B5F6',
};

export const GRADIENTS = {
  PRIMARY: ['#8D6E63', '#A1887F'],
  SUCCESS: ['#388E3C', '#4CAF50'], 
  WARNING: ['#FFD54F', '#FFECB3'],
  WEATHER: ['#64B5F6', '#90CAF9'],
  DANGER: ['#FF8A65', '#FFAB91'],
};

export const TYPOGRAPHY = {
  h1: { fontSize: 28, fontWeight: '600', lineHeight: 34 },
  h2: { fontSize: 22, fontWeight: '500', lineHeight: 28 },
  h3: { fontSize: 18, fontWeight: '500', lineHeight: 24 },
  body: { fontSize: 16, fontWeight: '400', lineHeight: 22 },
  caption: { fontSize: 14, fontWeight: '300', lineHeight: 18 },
};

export const SPACING = {
  xs: 4,
  sm: 8, 
  md: 16,
  lg: 24,
  xl: 32,
  xxl: 40,
};

export const HAPTIC_FEEDBACK = {
  URGENT: () => Vibration.vibrate([0, 500, 200, 500]),
  WARNING: () => Vibration.vibrate(400),
  INFO: () => Vibration.vibrate(200),
  SUCCESS: () => Vibration.vibrate([0, 100, 50, 100]),
};

export const SHADOWS = {
  light: {
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 2,
  },
  medium: {
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.12,
    shadowRadius: 8,
    elevation: 4,
  },
  heavy: {
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 8 },
    shadowOpacity: 0.15,
    shadowRadius: 16,
    elevation: 8,
  },
};
