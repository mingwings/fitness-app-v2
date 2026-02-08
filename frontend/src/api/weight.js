import api from './client';

export const listWeight = (params) => api.get('/api/weight', { params }).then((r) => r.data);
export const createWeight = (data) => api.post('/api/weight', data).then((r) => r.data);
export const updateWeight = (id, data) => api.put(`/api/weight/${id}`, data).then((r) => r.data);
export const deleteWeight = (id) => api.delete(`/api/weight/${id}`).then((r) => r.data);
