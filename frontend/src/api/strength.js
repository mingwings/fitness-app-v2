import api from './client';

export const listExercises = (params) => api.get('/api/exercises', { params }).then((r) => r.data);
export const createExercise = (data) => api.post('/api/exercises', data).then((r) => r.data);

export const listStrengthSessions = (params) => api.get('/api/strength', { params }).then((r) => r.data);
export const getStrengthSession = (id) => api.get(`/api/strength/${id}`).then((r) => r.data);
export const createStrengthSession = (data) => api.post('/api/strength', data).then((r) => r.data);
export const updateStrengthSession = (id, data) => api.put(`/api/strength/${id}`, data).then((r) => r.data);
export const deleteStrengthSession = (id) => api.delete(`/api/strength/${id}`).then((r) => r.data);

export const getPreviousExerciseData = (exerciseId) => api.get(`/api/strength/previous/${exerciseId}`).then((r) => r.data);
