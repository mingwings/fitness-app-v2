import api from './client';

export const getUsers = () => api.get('/auth/users').then((r) => r.data);
export const login = (userId) => api.post('/auth/login', { user_id: userId }).then((r) => r.data);
export const logout = () => api.post('/auth/logout').then((r) => r.data);
export const getMe = () => api.get('/auth/me').then((r) => r.data);
