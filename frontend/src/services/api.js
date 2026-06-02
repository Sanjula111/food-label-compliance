import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

// Attach token
api.interceptors.request.use((config) => {
  const auth = JSON.parse(localStorage.getItem('labelscan-auth') || '{}')
  const token = auth?.state?.token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('labelscan-auth')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const authAPI = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  demoLogin: () => api.post('/auth/demo-login'),
  me: () => api.get('/auth/me'),
}

export const labelsAPI = {
  upload: (formData, onProgress) =>
    api.post('/labels/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: onProgress,
    }),
  list: (skip = 0, limit = 20) => api.get(`/labels/?skip=${skip}&limit=${limit}`),
  get: (id) => api.get(`/labels/${id}`),
  delete: (id) => api.delete(`/labels/${id}`),
}

export const dashboardAPI = {
  stats: () => api.get('/dashboard/stats'),
}

export const adminAPI = {
  listRules: () => api.get('/admin/rules'),
  createRule: (data) => api.post('/admin/rules', data),
  updateRule: (id, data) => api.put(`/admin/rules/${id}`, data),
  deleteRule: (id) => api.delete(`/admin/rules/${id}`),
  listUsers: () => api.get('/admin/users'),
}

export const reportsAPI = {
  download: (id) =>
    api.get(`/reports/download/${id}`, { responseType: 'blob' }),
}

export default api
