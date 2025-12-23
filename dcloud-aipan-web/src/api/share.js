import request from './request'

// 获取我的分享列表
export const getShareList = () => {
  return request({
    url: '/share/v1/list',
    method: 'get'
  })
}

// 创建分享链接
export const createShare = (data) => {
  return request({
    url: '/share/v1/create',
    method: 'post',
    data
  })
}

// 取消分享
export const cancelShare = (data) => {
  return request({
    url: '/share/v1/cancel',
    method: 'post',
    data
  })
}

// 访问分享
export const visitShare = (shareId) => {
  return request({
    url: '/share/v1/visit',
    method: 'get',
    params: { shareId }
  })
}

// 校验分享码
export const checkShareCode = (data) => {
  return request({
    url: '/share/v1/check_share_code',
    method: 'post',
    data
  })
}

// 查看分享详情
export const getShareDetail = () => {
  return request({
    url: '/share/v1/detail',
    method: 'get'
  })
}

// 查看分享文件列表
export const listShareFile = (data) => {
  return request({
    url: '/share/v1/list_share_file',
    method: 'post',
    data
  })
}

// 文件转存
export const transferShareFile = (data) => {
  return request({
    url: '/share/v1/transfer',
    method: 'post',
    data
  })
}