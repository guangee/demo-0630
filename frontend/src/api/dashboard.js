import request from './request'

export function getAdminDashboardApi() {
  return request.get('/dashboard/admin')
}

export function getStudentDashboardApi() {
  return request.get('/dashboard/student')
}

export function getAdminReportsApi() {
  return request.get('/dashboard/admin/reports')
}
