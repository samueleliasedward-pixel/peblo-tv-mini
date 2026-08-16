import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const catalog = {
  // Get full catalogue
  getCatalogue: () => api.get('/api/v1/catalog/'),
  
  // Search with filters
  search: (params: { q?: string; category?: string; language?: string; section?: string }) =>
    api.get('/api/v1/catalog/search', { params }),
  
  // Get show detail
  getShow: (slug: string) => api.get(`/api/v1/catalog/show/${slug}`),
};

export default api;