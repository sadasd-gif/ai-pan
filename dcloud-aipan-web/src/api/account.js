import request from './request'

// 用户注册
export const register = (data) => {
  return request({
    url: '/account/v1/register',
    method: 'post',
    data
  })
}

// 用户登录
export const login = (data) => {
  return request({
    url: '/account/v1/login',
    method: 'post',
    data
  })
}

// 上传头像
export const uploadAvatar = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return request({
    url: '/account/v1/upload_avatar',
    method: 'post',
    data: formData,
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

// 获取用户详情
export const getUserDetail = () => {
  return request({
    url: '/account/v1/detail',
    method: 'get'
  })
}