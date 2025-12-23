import request from './request'

/**
 * Agent智能助手API
 */

// Agent对话
export function agentChat(data) {
  return request({
    url: '/agent/v1/chat',
    method: 'post',
    data
  })
}

// 执行任务
export function executeTask(data) {
  return request({
    url: '/agent/v1/task/execute',
    method: 'post',
    data
  })
}

// 获取会话历史
export function getSessionHistory(sessionId, limit = 20) {
  return request({
    url: '/agent/v1/session/history',
    method: 'get',
    params: { sessionId, limit }
  })
}

// 清除会话
export function clearSession(sessionId) {
  return request({
    url: '/agent/v1/session/clear',
    method: 'delete',
    params: { sessionId }
  })
}

// 列出所有会话
export function listSessions() {
  return request({
    url: '/agent/v1/session/list',
    method: 'get'
  })
}

// 获取可用工具
export function getTools() {
  return request({
    url: '/agent/v1/tools',
    method: 'get'
  })
}