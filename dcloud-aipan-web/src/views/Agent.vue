<template>
  <div class="agent-container">
    <div class="agent-header">
      <h2>🤖 AI智能助手</h2>
      <div class="header-actions">
        <el-button size="small" @click="showSessions">会话列表</el-button>
        <el-button size="small" @click="showTools">可用工具</el-button>
        <el-button size="small" type="danger" @click="handleClearChat">清空对话</el-button>
      </div>
    </div>

    <div class="chat-container" ref="chatContainer">
      <div v-if="messages.length === 0" class="empty-chat">
        <el-empty description="开始与AI助手对话">
          <p class="tips">💡 试试问我：</p>
          <ul class="example-list">
            <li @click="sendExample('帮我统计一下我有多少个文件')">帮我统计一下我有多少个文件</li>
            <li @click="sendExample('帮我找一下关于项目的文档')">帮我找一下关于项目的文档</li>
            <li @click="sendExample('分析一下我的文件分类情况')">分析一下我的文件分类情况</li>
          </ul>
        </el-empty>
      </div>

      <div v-for="(msg, index) in messages" :key="index" class="message-item" :class="msg.role">
        <div class="message-avatar">
          <el-avatar v-if="msg.role === 'user'" :size="36">我</el-avatar>
          <el-avatar v-else :size="36" style="background: #409eff">AI</el-avatar>
        </div>
        <div class="message-content">
          <div class="message-text" v-html="formatMessage(msg.content)"></div>
          <div v-if="msg.tools_used && msg.tools_used.length > 0" class="tools-used">
            <el-tag v-for="tool in msg.tools_used" :key="tool.tool" size="small" type="info">
              🔧 {{ tool.tool }}
            </el-tag>
          </div>
          <div class="message-time">{{ formatTime(msg.timestamp) }}</div>
        </div>
      </div>

      <div v-if="loading" class="message-item assistant">
        <div class="message-avatar">
          <el-avatar :size="36" style="background: #409eff">AI</el-avatar>
        </div>
        <div class="message-content">
          <div class="typing-indicator">
            <span></span><span></span><span></span>
          </div>
        </div>
      </div>
    </div>

    <div class="input-container">
      <el-input
        v-model="inputMessage"
        placeholder="输入消息，按Enter发送..."
        @keyup.enter="sendMessage"
        :disabled="loading"
        clearable
      >
        <template #append>
          <el-button @click="sendMessage" :loading="loading" type="primary">
            发送
          </el-button>
        </template>
      </el-input>
    </div>

    <!-- 会话列表对话框 -->
    <el-dialog v-model="sessionsDialog" title="会话历史" width="500px">
      <el-scrollbar height="400px">
        <div v-for="session in sessions" :key="session.session_id" class="session-item" @click="loadSession(session.session_id)">
          <div class="session-title">{{ session.last_message || '新会话' }}</div>
          <div class="session-info">
            <span>{{ session.message_count }} 条消息</span>
            <span>{{ formatTime(session.last_time) }}</span>
          </div>
        </div>
      </el-scrollbar>
    </el-dialog>

    <!-- 工具列表对话框 -->
    <el-dialog v-model="toolsDialog" title="可用工具" width="600px">
      <el-scrollbar height="400px">
        <div v-for="tool in tools" :key="tool.name" class="tool-item">
          <h4>🔧 {{ tool.name }}</h4>
          <p>{{ tool.description }}</p>
        </div>
      </el-scrollbar>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { agentChat, getSessionHistory, clearSession, listSessions, getTools } from '@/api/agent'

const messages = ref([])
const inputMessage = ref('')
const loading = ref(false)
const sessionId = ref('session_' + Date.now())
const chatContainer = ref(null)
const sessionsDialog = ref(false)
const toolsDialog = ref(false)
const sessions = ref([])
const tools = ref([])

// 格式化消息（支持Markdown）
const formatMessage = (text) => {
  if (!text) return ''
  return text
    .replace(/\n/g, '<br>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
}

// 格式化时间
const formatTime = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

// 发送示例消息
const sendExample = (text) => {
  inputMessage.value = text
  sendMessage()
}

// 发送消息
const sendMessage = async () => {
  if (!inputMessage.value.trim() || loading.value) return

  const userMessage = {
    role: 'user',
    content: inputMessage.value,
    timestamp: new Date().toISOString()
  }
  messages.value.push(userMessage)
  
  const messageText = inputMessage.value
  inputMessage.value = ''
  loading.value = true
  
  await nextTick()
  scrollToBottom()

  try {
    // 注意：响应拦截器已经返回了 res.data，所以 response 直接就是 Python 返回的数据
    const response = await agentChat({
      message: messageText,
      session_id: sessionId.value,
      stream: false
    })

    // response 现在直接是 {success: true, message: "...", tools_used: [], ...}
    if (response && response.success) {
      const assistantMessage = {
        role: 'assistant',
        content: response.message,
        tools_used: response.tools_used || [],
        timestamp: new Date().toISOString()
      }
      messages.value.push(assistantMessage)
      
      await nextTick()
      scrollToBottom()
    } else {
      // 显示错误信息
      const errorMsg = response?.message || '发送失败'
      ElMessage.error(errorMsg)
    }
  } catch (error) {
    console.error('发送消息失败:', error)
    ElMessage.error('发送失败: ' + (error.message || '网络错误'))
  } finally {
    loading.value = false
  }
}

// 滚动到底部
const scrollToBottom = () => {
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

// 清空对话
const handleClearChat = () => {
  messages.value = []
  sessionId.value = 'session_' + Date.now()
  ElMessage.success('对话已清空')
}

// 显示会话列表
const showSessions = async () => {
  try {
    const response = await listSessions()
    // 响应拦截器已经返回了 res.data
    if (response && response.sessions) {
      sessions.value = response.sessions || []
      sessionsDialog.value = true
    }
  } catch (error) {
    ElMessage.error('获取会话列表失败')
  }
}

// 加载会话
const loadSession = async (sid) => {
  try {
    const response = await getSessionHistory(sid, 50)
    // 响应拦截器已经返回了 res.data
    if (response && response.messages) {
      messages.value = response.messages || []
      sessionId.value = sid
      sessionsDialog.value = false
      await nextTick()
      scrollToBottom()
      ElMessage.success('会话已加载')
    }
  } catch (error) {
    ElMessage.error('加载会话失败')
  }
}

// 显示工具列表
const showTools = async () => {
  try {
    const response = await getTools()
    // 响应拦截器已经返回了 res.data
    if (response && response.tools) {
      tools.value = response.tools || []
      toolsDialog.value = true
    }
  } catch (error) {
    ElMessage.error('获取工具列表失败')
  }
}

onMounted(() => {
  // 初始化
})
</script>

<style scoped>
.agent-container {
  height: calc(100vh - 100px);
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
  border-radius: 8px;
  overflow: hidden;
}

.agent-header {
  padding: 16px 20px;
  background: white;
  border-bottom: 1px solid #ebeef5;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.agent-header h2 {
  margin: 0;
  font-size: 18px;
}

.chat-container {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.empty-chat {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.tips {
  margin: 20px 0 10px;
  color: #606266;
}

.example-list {
  list-style: none;
  padding: 0;
}

.example-list li {
  padding: 8px 16px;
  margin: 8px 0;
  background: #ecf5ff;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.example-list li:hover {
  background: #409eff;
  color: white;
}

.message-item {
  display: flex;
  margin-bottom: 20px;
  animation: fadeIn 0.3s;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.message-item.user {
  flex-direction: row-reverse;
}

.message-avatar {
  margin: 0 12px;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 8px;
  background: white;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.message-item.user .message-content {
  background: #409eff;
  color: white;
}

.message-text {
  line-height: 1.6;
  word-wrap: break-word;
}

.message-text :deep(code) {
  background: #f4f4f5;
  padding: 2px 6px;
  border-radius: 3px;
  font-family: monospace;
}

.tools-used {
  margin-top: 8px;
}

.tools-used .el-tag {
  margin-right: 8px;
}

.message-time {
  font-size: 12px;
  color: #909399;
  margin-top: 6px;
}

.message-item.user .message-time {
  color: rgba(255,255,255,0.8);
}

.typing-indicator {
  display: flex;
  gap: 4px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: #409eff;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out both;
}

.typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
.typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0); }
  40% { transform: scale(1); }
}

.input-container {
  padding: 16px 20px;
  background: white;
  border-top: 1px solid #ebeef5;
}

.session-item {
  padding: 12px;
  margin-bottom: 8px;
  background: #f5f7fa;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.session-item:hover {
  background: #ecf5ff;
}

.session-title {
  font-weight: bold;
  margin-bottom: 6px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-info {
  font-size: 12px;
  color: #909399;
  display: flex;
  justify-content: space-between;
}

.tool-item {
  padding: 12px;
  margin-bottom: 12px;
  background: #f5f7fa;
  border-radius: 4px;
}

.tool-item h4 {
  margin: 0 0 8px 0;
  color: #409eff;
}

.tool-item p {
  margin: 0;
  color: #606266;
  line-height: 1.5;
}
</style>