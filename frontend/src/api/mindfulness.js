import api from './client';

export const listSessions = (params) => api.get('/api/mindfulness', { params }).then((r) => r.data);
export const createSession = (data) => api.post('/api/mindfulness', data).then((r) => r.data);
export const updateSession = (id, data) => api.put(`/api/mindfulness/${id}`, data).then((r) => r.data);
export const deleteSession = (id) => api.delete(`/api/mindfulness/${id}`).then((r) => r.data);

export const listMindfulnessTypes = (params) => api.get('/api/mindfulness-types', { params }).then((r) => r.data);
export const createMindfulnessType = (data) => api.post('/api/mindfulness-types', data).then((r) => r.data);
