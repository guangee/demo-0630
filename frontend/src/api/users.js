import request from './request'

export function getUsersApi(params) {
  return request.get('/users', { params })
}

export function createUserApi(data) {
  return request.post('/users', data)
}

export function updateUserApi(id, data) {
  return request.put(`/users/${id}`, data)
}

export function resetPasswordApi(id, new_password) {
  return request.put(`/users/${id}/reset-password`, { new_password })
}
