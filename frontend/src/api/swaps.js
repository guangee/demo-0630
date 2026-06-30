import request from './request'

export function createSwapApi(data) {
  return request.post('/swaps', data)
}

export function getMySwapsApi() {
  return request.get('/swaps/mine')
}

export function getSwapsApi(params) {
  return request.get('/swaps', { params })
}

export function approveSwapApi(id) {
  return request.put(`/swaps/${id}/approve`)
}

export function rejectSwapApi(id, reject_reason) {
  return request.put(`/swaps/${id}/reject`, { reject_reason })
}
