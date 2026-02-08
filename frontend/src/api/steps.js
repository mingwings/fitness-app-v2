import api from './client';

export const listSteps = (params) => api.get('/api/steps', { params }).then((r) => r.data);
export const createSteps = (data) => api.post('/api/steps', data).then((r) => r.data);
export const updateSteps = (id, data) => api.put(`/api/steps/${id}`, data).then((r) => r.data);
export const deleteSteps = (id) => api.delete(`/api/steps/${id}`).then((r) => r.data);
