// FarmerApp_frontend/api/FarmAIClient.js
const API_BASE_URL = 'http://10.169.144.174:8000';  // Your FarmAI backend

export class FarmAIClient {
  static async testConnection() {
    try {
      const response = await fetch(`${API_BASE_URL}/`);
      const data = await response.json();
      console.log('🟢 Connected to FarmAI:', data.service);
      return data;
    } catch (error) {
      console.error('❌ FarmAI connection failed:', error);
      throw new Error('Cannot connect to FarmAI backend. Make sure backend is running on localhost:8000');
    }
  }

  static async registerFarmer(farmerData) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/farmers/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(farmerData)
      });
      
      if (!response.ok) {
        throw new Error(`Registration failed: ${response.status}`);
      }
      
      const data = await response.json();
      console.log('✅ Farmer registered:', data.name);
      return data;
    } catch (error) {
      console.error('❌ Farmer registration failed:', error);
      throw error;
    }
  }

  static async generateRecommendations(farmerId, sensorData, domain = null) {
    try {
      const payload = {
        farmer_id: farmerId,
        realtime_data: sensorData
      };
      
      if (domain) {
        payload.specific_domain = domain;
      }

      const response = await fetch(`${API_BASE_URL}/api/v1/recommendations/generate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload)
      });
      
      if (!response.ok) {
        throw new Error(`Recommendation generation failed: ${response.status}`);
      }
      
      const data = await response.json();
      console.log('🤖 Generated recommendations:', data.total_recommendations);
      return data;
    } catch (error) {
      console.error('❌ Recommendation generation failed:', error);
      throw error;
    }
  }

  static async getSystemHealth() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/health/status`);
      const data = await response.json();
      return data;
    } catch (error) {
      console.error('❌ Health check failed:', error);
      throw error;
    }
  }
}
