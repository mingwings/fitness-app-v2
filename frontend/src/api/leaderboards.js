import api from './client';

export const getLeaderboard = (type, params) =>
  api.get(`/api/leaderboards/${type}`, { params }).then((r) => r.data);

export const getTeams = () => api.get('/api/leaderboards/teams').then((r) => r.data);
