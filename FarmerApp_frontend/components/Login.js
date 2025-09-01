// FarmerApp_frontend/components/Login.js
import React, { useState } from "react";
import { View, Text, TextInput, Image, StyleSheet, TouchableOpacity, KeyboardAvoidingView, Platform, Alert } from "react-native";

export default function LoginScreen({ navigation }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async () => {
    if (!email || !password) {
      Alert.alert("Error", "Please enter both email and password");
      return;
    }

    setLoading(true);
    try {
      // Your existing backend login
      const response = await fetch("http://10.169.144.174:5000/api/auth/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ email, password }),
      });

      const data = await response.json();

      if (response.ok) {
        Alert.alert("Success", data.message);
        
        // 🆕 Navigate to FarmAI Dashboard with user data
        navigation.navigate("FarmAIDashboard", { 
          userEmail: email,
          userName: data.name || email.split('@')[0], // Use name from response or email prefix
          userPhone: data.phone || "+91" + Math.floor(Math.random() * 10000000000), // Generate phone if not available
          userToken: data.token, // Pass token if your backend provides one
          userId: data.userId || data.id // Pass user ID if available
        });
        
      } else {
        Alert.alert("Error", data.message || "Login failed");
      }
    } catch (error) {
      console.error(error);
      Alert.alert("Error", "Unable to login. Check backend server.");
    }
    setLoading(false);
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === "ios" ? "padding" : undefined}
    >
      <View style={styles.loginBox}>
        <Image 
          source={{ uri: "https://via.placeholder.com/100x100.png?text=🌾" }}
          style={styles.logo}
        />

        <Text style={styles.title}>Welcome to FarmAI</Text>
        <Text style={styles.subtitle}>Smart Farming Solutions</Text>

        <TextInput
          style={styles.input}
          placeholder="Email"
          value={email}
          onChangeText={setEmail}
          keyboardType="email-address"
          autoCapitalize="none"
          editable={!loading}
        />

        <TextInput
          style={styles.input}
          placeholder="Password"
          value={password}
          onChangeText={setPassword}
          secureTextEntry
          editable={!loading}
        />

        <TouchableOpacity
          style={[styles.button, loading && styles.buttonDisabled]}
          onPress={handleLogin}
          disabled={loading}
        >
          <Text style={styles.buttonText}>
            {loading ? "Logging in..." : "Login to FarmAI"}
          </Text>
        </TouchableOpacity>

        <TouchableOpacity onPress={() => navigation.navigate("Signup")}>
          <Text style={styles.signupText}>Don't have an account? Sign Up</Text>
        </TouchableOpacity>
        
        {/* 🆕 Add FarmAI Demo Button */}
        <TouchableOpacity 
          style={styles.demoButton}
          onPress={() => navigation.navigate("FarmAIDashboard", {
            userEmail: "demo@farmai.com",
            userName: "Demo Farmer",
            userPhone: "+919876543210",
            isDemo: true
          })}
        >
          <Text style={styles.demoButtonText}>🌾 Try FarmAI Demo</Text>
        </TouchableOpacity>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: { 
    flex: 1, 
    backgroundColor: "#d0f0c0", 
    justifyContent: "center", 
    alignItems: "center", 
    paddingHorizontal: 20 
  },
  loginBox: { 
    width: "100%", 
    maxWidth: 400, 
    backgroundColor: "#fff", 
    padding: 30, 
    borderRadius: 20, 
    alignItems: "center", 
    shadowColor: "#000", 
    shadowOpacity: 0.1, 
    shadowOffset: { width: 0, height: 5 }, 
    shadowRadius: 10, 
    elevation: 5 
  },
  logo: { 
    width: 100, 
    height: 100, 
    marginBottom: 20, 
    borderRadius: 20 
  },
  title: { 
    fontSize: 24, 
    fontWeight: "bold", 
    color: "#4CAF50", 
    marginBottom: 5 
  },
  subtitle: {
    fontSize: 14,
    color: "#666",
    marginBottom: 20,
    textAlign: "center"
  },
  input: { 
    width: "100%", 
    height: 50, 
    backgroundColor: "#f5f5f5", 
    borderRadius: 10, 
    borderWidth: 1, 
    borderColor: "#ddd", 
    paddingHorizontal: 15, 
    marginVertical: 10 
  },
  button: { 
    width: "100%", 
    height: 50, 
    backgroundColor: "#4CAF50", 
    borderRadius: 10, 
    justifyContent: "center", 
    alignItems: "center", 
    marginTop: 15 
  },
  buttonDisabled: {
    backgroundColor: "#A5D6A7"
  },
  buttonText: { 
    color: "#fff", 
    fontSize: 18, 
    fontWeight: "bold" 
  },
  signupText: { 
    color: "#4CAF50", 
    marginTop: 15, 
    fontSize: 16, 
    textAlign: "center" 
  },
  demoButton: {
    width: "100%",
    height: 45,
    backgroundColor: "#FF9800",
    borderRadius: 10,
    justifyContent: "center",
    alignItems: "center",
    marginTop: 10
  },
  demoButtonText: {
    color: "#fff",
    fontSize: 16,
    fontWeight: "600"
  }
});
