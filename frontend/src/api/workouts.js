import api from './client';

export const listWorkouts = (params) => api.get('/api/workouts', { params }).then((r) => r.data);
export const createWorkout = (data) => api.post('/api/workouts', data).then((r) => r.data);
export const updateWorkout = (id, data) => api.put(`/api/workouts/${id}`, data).then((r) => r.data);
export const deleteWorkout = (id) => api.delete(`/api/workouts/${id}`).then((r) => r.data);

export const listExerciseTypes = (params) => api.get('/api/exercise-types', { params }).then((r) => r.data);
export const createExerciseType = (data) => api.post('/api/exercise-types', data).then((r) => r.data);
