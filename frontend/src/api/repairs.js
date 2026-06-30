import request from './request'

export function createRepairApi(data) {
  return request.post('/repairs', data)
}

export function getMyRepairsApi() {
  return request.get('/repairs/mine')
}

export function getRepairsApi(params) {
  return request.get('/repairs', { params })
}

export function getRepairApi(id) {
  return request.get(`/repairs/${id}`)
}

export function updateRepairApi(id, data) {
  return request.put(`/repairs/${id}`, data)
}

export const FAULT_TYPE_OPTIONS = [
  { value: 'water_electric', label: '水电' },
  { value: 'furniture', label: '家具' },
  { value: 'door_window', label: '门窗' },
  { value: 'network', label: '网络' },
  { value: 'other', label: '其他' },
]

export const REPAIR_STATUS_OPTIONS = [
  { value: 'pending', label: '待处理' },
  { value: 'in_progress', label: '处理中' },
  { value: 'completed', label: '已完成' },
  { value: 'closed', label: '已关闭' },
]

export function faultTypeLabel(v) {
  return FAULT_TYPE_OPTIONS.find((o) => o.value === v)?.label || v
}

export function repairStatusLabel(v) {
  return REPAIR_STATUS_OPTIONS.find((o) => o.value === v)?.label || v
}

export function repairStatusType(v) {
  return { pending: 'warning', in_progress: 'primary', completed: 'success', closed: 'info' }[v] || 'info'
}
