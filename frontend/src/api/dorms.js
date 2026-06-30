import request from './request'

export function getAssignmentsApi(params) {
  return request.get('/assignments', { params })
}

export function createAssignmentApi(data) {
  return request.post('/assignments', data)
}

export function updateAssignmentApi(id, data) {
  return request.put(`/assignments/${id}`, data)
}

export function deleteAssignmentApi(id) {
  return request.delete(`/assignments/${id}`)
}

export function getFloorViewApi(buildingId, floor) {
  return request.get(`/floors/${buildingId}/${floor}`)
}

export function getMyDormApi() {
  return request.get('/students/me/dorm')
}
