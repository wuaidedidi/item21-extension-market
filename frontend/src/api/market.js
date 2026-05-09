import request from '../utils/request'

export const authApi = {
  login: (data) => request.post('/auth/login', data),
  register: (data) => request.post('/auth/register', data),
  me: () => request.get('/auth/me'),
  updateMe: (data) => request.put('/auth/me', data),
  changePassword: (data) => request.put('/auth/me/password', data)
}

export const dashboardApi = {
  metrics: () => request.get('/dashboard/metrics'),
  series: () => request.get('/dashboard/series')
}

export const categoryApi = {
  list: () => request.get('/categories'),
  create: (data) => request.post('/categories', data),
  update: (id, data) => request.put(`/categories/${id}`, data),
  remove: (id) => request.delete(`/categories/${id}`)
}

export const extensionApi = {
  list: (params) => request.get('/extensions', { params }),
  detail: (id) => request.get(`/extensions/${id}`),
  create: (data) => request.post('/extensions', data),
  update: (id, data) => request.put(`/extensions/${id}`, data),
  submit: (id) => request.post(`/extensions/${id}/submit`),
  review: (id, data) => request.post(`/extensions/${id}/review`, data),
  publishVersion: (id, data) => request.post(`/extensions/${id}/versions`, data),
  addCompatibility: (id, data) => request.post(`/extensions/${id}/compatibility`, data),
  install: (id, data) => request.post(`/extensions/${id}/install`, data),
  comment: (id, data) => request.post(`/extensions/${id}/comments`, data),
  reviews: (id) => request.get(`/extensions/${id}/reviews`),
  versions: (id) => request.get(`/extensions/${id}/versions`),
  compatibility: (id) => request.get(`/extensions/${id}/compatibility`),
  records: () => request.get('/extensions/install-records'),
  toggleRecord: (id) => request.post(`/extensions/records/${id}/toggle`),
  upgradeRecord: (id) => request.post(`/extensions/records/${id}/upgrade`)
}
