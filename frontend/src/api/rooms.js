import request from './request'

export function getRoomsApi(params) {
  return request.get('/rooms', { params })
}

export function createRoomApi(data) {
  return request.post('/rooms', data)
}

export function updateRoomApi(id, data) {
  return request.put(`/rooms/${id}`, data)
}

export function deleteRoomApi(id) {
  return request.delete(`/rooms/${id}`)
}
