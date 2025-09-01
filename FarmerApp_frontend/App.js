// FarmerApp_frontend/App.js - CLEAN VERSION
import React from "react";
import { NavigationContainer } from "@react-navigation/native";
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import LoginScreen from "./components/Login";
import SignupScreen from "./components/Signup";
import FarmAIDashboard from "./components/FarmAIDashboard";
import AllAdvicesScreen from "./components/AllAdvicesScreen";
import ChatBotScreen from "./components/ChatBotScreen";

const Stack = createNativeStackNavigator();

export default function App() {
  return (
    <NavigationContainer>
      <Stack.Navigator
        initialRouteName="Login"
        screenOptions={{ headerShown: false }}
      >
        <Stack.Screen name="Login" component={LoginScreen} />
        <Stack.Screen name="Signup" component={SignupScreen} />
        <Stack.Screen name="FarmAIDashboard" component={FarmAIDashboard} />
        <Stack.Screen name="AllAdvices" component={AllAdvicesScreen} />
        <Stack.Screen name="ChatBot" component={ChatBotScreen} />
      </Stack.Navigator>
    </NavigationContainer>
  );
}
