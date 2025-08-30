import React, { useState } from "react";
import { View, Text, TextInput, Image, StyleSheet, TouchableOpacity, KeyboardAvoidingView, Platform, Alert } from "react-native";

export default function LoginScreen({ navigation }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleLogin = async () => {
    if (!email || !password) {
      Alert.alert("Error", "Please enter both email and password");
      return;
    }

    try {
      const response = await fetch("http://10.141.3.16:5000/api/auth/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ email, password }),
      });

      const data = await response.json();

      if (response.ok) {
        Alert.alert("Success", data.message);
        // Optionally navigate to a Home screen
        // navigation.navigate("Home");
      } else {
        Alert.alert("Error", data.message || "Login failed");
      }
    } catch (error) {
      console.error(error);
      Alert.alert("Error", "Unable to login. Check backend server.");
    }
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === "ios" ? "padding" : undefined}
    >
      <View style={styles.loginBox}>
        <Image 
          source={{ uri: "https://via.placeholder.com/100x100.png?text=FarmerApp" }}
          style={styles.logo}
        />

        <Text style={styles.title}>Welcome</Text>

        <TextInput
          style={styles.input}
          placeholder="Email"
          value={email}
          onChangeText={setEmail}
          keyboardType="email-address"
          autoCapitalize="none"
        />

        <TextInput
          style={styles.input}
          placeholder="Password"
          value={password}
          onChangeText={setPassword}
          secureTextEntry
        />

        <TouchableOpacity
          style={styles.button}
          onPress={handleLogin}
        >
          <Text style={styles.buttonText}>Login</Text>
        </TouchableOpacity>

        <TouchableOpacity onPress={() => navigation.navigate("Signup")}>
          <Text style={styles.signupText}>Don't have an account? Sign Up</Text>
        </TouchableOpacity>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#d0f0c0", justifyContent: "center", alignItems: "center", paddingHorizontal: 20 },
  loginBox: { width: "100%", maxWidth: 400, backgroundColor: "#fff", padding: 30, borderRadius: 20, alignItems: "center", shadowColor: "#000", shadowOpacity: 0.1, shadowOffset: { width: 0, height: 5 }, shadowRadius: 10, elevation: 5 },
  logo: { width: 100, height: 100, marginBottom: 20, borderRadius: 20 },
  title: { fontSize: 24, fontWeight: "bold", color: "#4CAF50", marginBottom: 20 },
  input: { width: "100%", height: 50, backgroundColor: "#f5f5f5", borderRadius: 10, borderWidth: 1, borderColor: "#ddd", paddingHorizontal: 15, marginVertical: 10 },
  button: { width: "100%", height: 50, backgroundColor: "#4CAF50", borderRadius: 10, justifyContent: "center", alignItems: "center", marginTop: 15 },
  buttonText: { color: "#fff", fontSize: 18, fontWeight: "bold" },
  signupText: { color: "#4CAF50", marginTop: 15, fontSize: 16, textAlign: "center" },
});
