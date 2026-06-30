import request from './request'

export function uploadImageApi(file) {
  const formData = new FormData()
  formData.append('file', file)
  return request.post('/uploads', formData)
}
