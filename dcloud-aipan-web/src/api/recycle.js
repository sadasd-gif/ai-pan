import request from './request'

// 获取回收站列表
export const getRecycleList = () => {
  return request({
    url: '/recycle/v1/list',
    method: 'get'
  })
}

// 彻底删除文件
export const deleteRecycle = (data) => {
  return request({
    url: '/recycle/v1/delete',
    method: 'post',
    data
  })
}

// 恢复文件
export const restoreRecycle = (data) => {
  return request({
    url: '/recycle/v1/restore',
    method: 'post',
    data
  })
}