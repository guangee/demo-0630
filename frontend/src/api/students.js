import request from './request'

export function getStudentsApi(params) {
  return request.get('/students', { params })
}

export function createStudentApi(data) {
  return request.post('/students', data)
}

export function updateStudentApi(id, data) {
  return request.put(`/students/${id}`, data)
}

export function deleteStudentApi(id) {
  return request.delete(`/students/${id}`)
}

export function getMyProfileApi() {
  return request.get('/students/me/profile')
}
