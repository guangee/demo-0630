import request from './request'

export function getClassesApi(params) {
  return request.get('/classes', { params })
}

export function getAllClassesApi() {
  return request.get('/classes', { params: { page: 1, page_size: 100 } })
}

export function createClassApi(data) {
  return request.post('/classes', data)
}

export function updateClassApi(id, data) {
  return request.put(`/classes/${id}`, data)
}

export function deleteClassApi(id) {
  return request.delete(`/classes/${id}`)
}
