import request from './request'

// 查询文件列表
export const getFileList = (parentId) => {
  return request({
    url: '/file/v1/list',
    method: 'get',
    params: { parent_id: parentId }
  })
}

// 创建文件夹
export const createFolder = (data) => {
  return request({
    url: '/file/v1/create_folder',
    method: 'post',
    data
  })
}

// 文件重命名
export const renameFile = (data) => {
  return request({
    url: '/file/v1/rename_file',
    method: 'post',
    data
  })
}

// 获取文件夹树
export const getFolderTree = () => {
  return request({
    url: '/file/v1/folder/tree',
    method: 'get'
  })
}

// 小文件上传
export const uploadFile = (data) => {
  return request({
    url: '/file/v1/upload',
    method: 'post',
    data,
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

// 文件秒传
export const secondUpload = (data) => {
  return request({
    url: '/file/v1/second_upload',
    method: 'post',
    data
  })
}

// 初始化分片上传任务
export const initFileChunkTask = (data) => {
  return request({
    url: '/file/v1/init_file_chunk_task',
    method: 'post',
    data
  })
}

// 获取分片上传地址
export const getFileChunkUploadUrl = (identifier, partNumber) => {
  return request({
    url: `/file/v1/get_file_chunk_upload_url/${identifier}/${partNumber}`,
    method: 'get'
  })
}

// 合并分片
export const mergeFileChunk = (data) => {
  return request({
    url: '/file/v1/merge_file_chunk',
    method: 'post',
    data
  })
}

// 查询分片上传进度
export const getChunkUploadProgress = (identifier) => {
  return request({
    url: `/file/v1/chunk_upload_progress/${identifier}`,
    method: 'get'
  })
}

// 文件批量移动
export const moveBatch = (data) => {
  return request({
    url: '/file/v1/move_batch',
    method: 'post',
    data
  })
}

// 文件批量复制
export const copyBatch = (data) => {
  return request({
    url: '/file/v1/copy_batch',
    method: 'post',
    data
  })
}

// 文件批量删除
export const delBatch = (data) => {
  return request({
    url: '/file/v1/del_batch',
    method: 'post',
    data
  })
}