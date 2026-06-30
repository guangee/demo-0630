import request from './request'

export function getBuildingsApi(params) {
  return request.get('/buildings', { params })
}

export function getAllBuildingsApi() {
  return request.get('/buildings', { params: { page: 1, page_size: 100 } })
}

export function createBuildingApi(data) {
  return request.post('/buildings', data)
}

export function updateBuildingApi(id, data) {
  return request.put(`/buildings/${id}`, data)
}

export function deleteBuildingApi(id) {
  return request.delete(`/buildings/${id}`)
}
