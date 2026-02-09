import api from './client';

export const getWearableStatus = () => api.get('/api/wearables/status').then((r) => r.data);
export const testAllConnectivity = () => api.get('/api/wearables/test-connectivity').then((r) => r.data);
export const testProviderConnectivity = (provider) => api.get(`/api/wearables/test-connectivity/${provider}`).then((r) => r.data);
export const getConnections = () => api.get('/api/wearables/connections').then((r) => r.data);
export const disconnectProvider = (provider) => api.post(`/api/wearables/disconnect/${provider}`).then((r) => r.data);
export const syncProvider = (provider) => api.post(`/api/wearables/sync/${provider}`).then((r) => r.data);
export const getFitbitAuthUrl = () => api.get('/api/wearables/fitbit/authorize').then((r) => r.data);
export const getWhoopAuthUrl = () => api.get('/api/wearables/whoop/authorize').then((r) => r.data);
