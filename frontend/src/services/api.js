import axios from 'axios';

const BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 60000,
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error.response?.data?.detail ||
      error.message ||
      'An unexpected error occurred';
    return Promise.reject(new Error(message));
  }
);

export const fetchHCPs = (search = '') =>
  api.get('/api/hcps', { params: search ? { search } : {} });

export const fetchHCP = (id) => api.get(`/api/hcps/${id}`);

export const fetchInteractions = () => api.get('/api/interactions');

export const fetchInteraction = (id) => api.get(`/api/interactions/${id}`);

export const saveInteraction = (data) => api.post('/api/interactions', data);

export const updateInteraction = (id, data) =>
  api.put(`/api/interactions/${id}`, data);

export const deleteInteraction = (id) => api.delete(`/api/interactions/${id}`);

export const sendChatMessage = (payload) => {
  // payload should include: message, interaction_id, current_form_state, preferred_language
  return api.post('/api/chat', payload);
};

export default api;
