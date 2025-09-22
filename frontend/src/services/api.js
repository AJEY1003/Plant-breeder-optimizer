import axios from 'axios';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`Making ${config.method?.toUpperCase()} request to ${config.url}`);
    return config;
  },
  (error) => {
    console.error('Request error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// API service functions
export const apiService = {
  // Health check
  async checkHealth() {
    try {
      const response = await api.get('/health');
      return response.data;
    } catch (error) {
      throw new Error('API is not available');
    }
  },

  // Get system artifacts and status
  async getSystemStatus() {
    try {
      const response = await api.get('/artifacts');
      return response.data;
    } catch (error) {
      throw new Error('Failed to get system status');
    }
  },

  // Get predictions with optional breeding recommendations
  async getPredictions(params = {}) {
    try {
      const response = await api.get('/predictions', { params });
      return response.data;
    } catch (error) {
      throw new Error('Failed to get predictions');
    }
  },

  // Get multi-trait predictions with comprehensive advice
  async getMultiTraitPredictions(params = {}) {
    try {
      const response = await api.get('/predictions/multi', { params });
      return response.data;
    } catch (error) {
      throw new Error('Failed to get multi-trait predictions');
    }
  },

  // Get best breeding partners
  async getBestPartners(seed, params = {}) {
    try {
      const response = await api.get('/best_partners', { 
        params: { seed, ...params } 
      });
      return response.data;
    } catch (error) {
      throw new Error('Failed to get breeding partners');
    }
  },

  // Get multi-trait best breeding partners
  async getMultiTraitBestPartners(seed, params = {}) {
    try {
      const response = await api.get('/best_partners_multi', { 
        params: { seed, ...params } 
      });
      return response.data;
    } catch (error) {
      throw new Error('Failed to get multi-trait breeding partners');
    }
  },

  // Get comprehensive breeding advice
  async getBreedingAdvice(genotype, growingConditions) {
    try {
      const response = await api.post(`/breeding_advice?genotype=${genotype}`, growingConditions);
      return response.data;
    } catch (error) {
      throw new Error('Failed to get breeding advice');
    }
  },

  // Get yield forecast
  async getYieldForecast(params = {}) {
    try {
      const response = await api.get('/yield_forecast', { params });
      return response.data;
    } catch (error) {
      throw new Error('Failed to get yield forecast');
    }
  },

  // Get technique guide
  async getTechniqueGuide(params = {}) {
    try {
      const response = await api.get('/technique_guide', { params });
      return response.data;
    } catch (error) {
      throw new Error('Failed to get technique guide');
    }
  },

  // Get all recommendations for a genotype (comprehensive)
  async getComprehensiveRecommendations(genotype, growingConditions) {
    try {
      const [
        predictions,
        multiTrait,
        partners,
        breedingAdvice,
        yieldForecast
      ] = await Promise.allSettled([
        this.getPredictions({
          top_k: 10,
          include_breeding_recommendations: true,
          ...growingConditions
        }),
        this.getMultiTraitPredictions({
          top_k: 5,
          include_breeding_recommendations: true,
          ...growingConditions
        }),
        this.getBestPartners(genotype, {
          top_k: 5,
          include_breeding_methods: true,
          ...growingConditions
        }),
        this.getBreedingAdvice(genotype, growingConditions),
        this.getYieldForecast({
          genotype,
          ...growingConditions
        })
      ]);

      return {
        predictions: predictions.status === 'fulfilled' ? predictions.value : null,
        multiTrait: multiTrait.status === 'fulfilled' ? multiTrait.value : null,
        partners: partners.status === 'fulfilled' ? partners.value : null,
        breedingAdvice: breedingAdvice.status === 'fulfilled' ? breedingAdvice.value : null,
        yieldForecast: yieldForecast.status === 'fulfilled' ? yieldForecast.value : null,
        errors: [
          predictions.status === 'rejected' ? predictions.reason : null,
          multiTrait.status === 'rejected' ? multiTrait.reason : null,
          partners.status === 'rejected' ? partners.reason : null,
          breedingAdvice.status === 'rejected' ? breedingAdvice.reason : null,
          yieldForecast.status === 'rejected' ? yieldForecast.reason : null,
        ].filter(Boolean)
      };
    } catch (error) {
      throw new Error('Failed to get comprehensive recommendations');
    }
  }
};

export default api;