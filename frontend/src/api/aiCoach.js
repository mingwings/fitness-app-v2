import api from './client';

export const checkAvailability = () => api.get('/api/ai-coach/availability').then((r) => r.data);
export const startSession = () => api.post('/api/ai-coach/start').then((r) => r.data);
export const sendMessage = (data) => api.post('/api/ai-coach/message', data).then((r) => r.data);
export const listSessions = () => api.get('/api/ai-coach/sessions').then((r) => r.data);
export const getSession = (id) => api.get(`/api/ai-coach/sessions/${id}`).then((r) => r.data);
