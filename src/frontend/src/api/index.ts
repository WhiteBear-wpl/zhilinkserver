import axios from 'axios';

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

export default api;

// Auth
export const authApi = {
  login: (data: { username: string; password: string }) => api.post('/auth/login', data),
  register: (data: { username: string; password: string; role: string }) => api.post('/auth/register', data),
  me: () => api.get('/auth/me'),
};

// Workorders
export const workorderApi = {
  list: (params?: Record<string, any>) => api.get('/workorders', { params }),
  get: (id: string) => api.get(`/workorders/${id}`),
  create: (data: any) => api.post('/workorders', data),
  updateStatus: (id: string, data: any) => api.patch(`/workorders/${id}/status`, data),
  slaOverdue: () => api.get('/workorders/sla/overdue'),
  slaStats: () => api.get('/workorders/sla/stats'),
};

// Providers
export const providerApi = {
  list: () => api.get('/providers'),
  get: (id: string) => api.get(`/providers/${id}`),
  create: (data: any) => api.post('/providers', data),
  update: (id: string, data: any) => api.put(`/providers/${id}`, data),
  delete: (id: string) => api.delete(`/providers/${id}`),
};

// Admin
export const adminApi = {
  listUsers: (role?: string) => api.get('/admin/users', { params: { role } }),
  getUser: (id: string) => api.get(`/admin/users/${id}`),
  updateUser: (id: string, data: any) => api.put(`/admin/users/${id}`, data),
  deleteUser: (id: string) => api.delete(`/admin/users/${id}`),
};

// SLA Rules
export const slaRuleApi = {
  list: () => api.get('/sla-rules'),
  get: (id: string) => api.get(`/sla-rules/${id}`),
  create: (data: any) => api.post('/sla-rules', data),
  update: (id: string, data: any) => api.put(`/sla-rules/${id}`, data),
  delete: (id: string) => api.delete(`/sla-rules/${id}`),
};

// Notifications
export const notifApi = {
  list: (params?: Record<string, any>) => api.get('/notifications', { params }),
  markRead: (id: string) => api.post(`/notifications/${id}/read`),
  markAllRead: () => api.post('/notifications/read-all'),
};