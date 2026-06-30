import request from './request'

export function getLostFoundListApi(params) {
  return request.get('/lost-found', { params })
}

export function getLostFoundApi(id) {
  return request.get(`/lost-found/${id}`)
}

export function createLostFoundApi(data) {
  return request.post('/lost-found', data)
}

export function updateLostFoundApi(id, data) {
  return request.put(`/lost-found/${id}`, data)
}

export function updateLostFoundStatusApi(id, status) {
  return request.put(`/lost-found/${id}/status`, { status })
}

export function deleteLostFoundApi(id) {
  return request.delete(`/lost-found/${id}`)
}

export const LOST_FOUND_TYPE_OPTIONS = [
  { value: 'lost', label: '寻物启事' },
  { value: 'found', label: '失物招领' },
]

export const LOST_FOUND_STATUS_OPTIONS = [
  { value: 'active', label: '进行中' },
  { value: 'claimed', label: '已认领' },
  { value: 'offline', label: '已下架' },
]

export function lostFoundTypeLabel(v) {
  return LOST_FOUND_TYPE_OPTIONS.find((o) => o.value === v)?.label || v
}

export function lostFoundStatusLabel(v) {
  return LOST_FOUND_STATUS_OPTIONS.find((o) => o.value === v)?.label || v
}

export function lostFoundStatusType(v) {
  return { active: 'success', claimed: 'info', offline: 'warning' }[v] || 'info'
}

export function lostFoundTypeTag(v) {
  return { lost: 'warning', found: 'primary' }[v] || 'info'
}
