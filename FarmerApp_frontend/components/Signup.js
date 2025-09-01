// FarmerApp_frontend/components/Signup.js
import React, { useState } from "react";
import { View, Text, TextInput, Image, StyleSheet, TouchableOpacity, KeyboardAvoidingView, Platform, Alert } from "react-native";

export default function SignupScreen({ navigation }) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [phone, setPhone] = useState(""); // 🆕 Add phone field for FarmAI
  const [loading, setLoading] = useState(false);

  const handleSignup = async () => {
    if (!name || !email || !password || !confirmPassword) {
      Alert.alert("Error", "All fields are required");
      return;
    }

    if (password !== confirmPassword) {
      Alert.alert("Error", "Passwords do not match");
      return;
    }

    // Basic phone validation (optional for FarmAI)
    if (phone && !/^\+?[0-9]{10,15}$/.test(phone.replace(/\s/g, ''))) {
      Alert.alert("Error", "Please enter a valid phone number");
      return;
    }

    setLoading(true);
    try {
      // Your existing backend signup
      const response = await fetch("http://10.169.144.174:5000/api/auth/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, password, phone }), // Include phone
      });

      const data = await response.json();

      if (response.ok) {
        Alert.alert(
          "Success", 
          data.message + "\n\nWould you like to explore FarmAI features now?",
          [
            {
              text: "Login Later",
              onPress: () => navigation.navigate("Login"),
              style: "cancel"
            },
            {
              text: "Explore FarmAI",
              onPress: () => navigation.navigate("FarmAIDashboard", {
                userEmail: email,
                userName: name,
                userPhone: phone || "+91" + Math.floor(Math.random() * 10000000000),
                isNewUser: true
              })
            }
          ]
        );
      } else {
        Alert.alert("Error", data.message || "Signup failed");
      }
    } catch (error) {
      console.error(error);
      Alert.alert("Error", "Unable to signup. Check backend server.");
    }
    setLoading(false);
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === "ios" ? "padding" : undefined}
    >
      <View style={styles.signupBox}>
        <Image
          source={{ uri: "https://via.placeholder.com/100x100.png?text=🌾" }}
          style={styles.logo}
        />

        <Text style={styles.title}>Join FarmAI</Text>
        <Text style={styles.subtitle}>Start Your Smart Farming Journey</Text>

        <TextInput 
          style={styles.input} 
          placeholder="Full Name" 
          value={name} 
          onChangeText={setName}
          editable={!loading}
        />
        
        <TextInput 
          style={styles.input} 
          placeholder="Email" 
          value={email} 
          onChangeText={setEmail} 
          keyboardType="email-address" 
          autoCapitalize="none"
          editable={!loading}
        />
        
        {/* 🆕 Add phone field for better FarmAI integration */}
        <TextInput 
          style={styles.input} 
          placeholder="Phone Number (Optional)" 
          value={phone} 
          onChangeText={setPhone} 
          keyboardType="phone-pad"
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
        
        <TextInput 
          style={styles.input} 
          placeholder="Confirm Password" 
          value={confirmPassword} 
          onChangeText={setConfirmPassword} 
          secureTextEntry
          editable={!loading}
        />

        <TouchableOpacity 
          style={[styles.button, loading && styles.buttonDisabled]} 
          onPress={handleSignup}
          disabled={loading}
        >
          <Text style={styles.buttonText}>
            {loading ? "Creating Account..." : "Create FarmAI Account"}
          </Text>
        </TouchableOpacity>

        <TouchableOpacity onPress={() => navigation.navigate("Login")}>
          <Text style={styles.loginText}>Already have an account? Login</Text>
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
  signupBox: { 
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
    marginVertical: 8 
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
  loginText: { 
    color: "#4CAF50", 
    marginTop: 15, 
    fontSize: 16, 
    textAlign: "center" 
  },
});
