import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const auth = {
  login: (email: string, password: string) =>
    api.post('/api/auth/login', { email, password }),
  register: (data: any) => api.post('/api/auth/register', data),
  me: () => api.get('/api/auth/me'),
};

export const admin = {
  // Shows
  getShows: () => api.get('/api/admin/shows'),
  createShow: (data: any) => api.post('/api/admin/shows', data),
  updateShow: (id: number, data: any) => api.put(`/api/admin/shows/${id}`, data),
  deleteShow: (id: number) => api.delete(`/api/admin/shows/${id}`),
  
  // Episodes
  getEpisodes: () => api.get('/api/admin/episodes'),
  createEpisode: (data: any) => api.post('/api/admin/episodes', data),
  updateEpisode: (id: number, data: any) => api.put(`/api/admin/episodes/${id}`, data),
  
  // Artwork
  uploadArtwork: (episodeId: number, type: string, file: File) => {
    const formData = new FormData();
    formData.append('artwork_type', type);
    formData.append('file', file);
    return api.post(`/api/admin/artwork/upload/${episodeId}`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  getArtwork: (episodeId: number) => api.get(`/api/admin/artwork/episode/${episodeId}`),
  deleteArtwork: (id: number) => api.delete(`/api/admin/artwork/${id}`),
  
  // Validation & Publish
  getValidationReport: () => api.get('/api/admin/validation/report'),
  publish: () => api.post('/api/admin/catalog/publish'),
  getPublishRuns: () => api.get('/api/admin/catalog/runs'),
};

export default api;