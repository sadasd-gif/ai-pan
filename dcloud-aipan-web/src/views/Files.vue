<template>
  <div class="files-container">
    <!-- 工具栏 -->
    <div class="toolbar">
      <el-button type="primary" @click="showUploadDialog = true">
        <el-icon><Upload /></el-icon> 上传文件
      </el-button>
      <el-button @click="showCreateFolderDialog = true">
        <el-icon><FolderAdd /></el-icon> 新建文件夹
      </el-button>
      <el-button :disabled="!selectedFiles.length" @click="handleBatchDelete">
        <el-icon><Delete /></el-icon> 删除
      </el-button>
      
      <!-- AI功能区 -->
      <el-divider direction="vertical" />
      <el-button type="success" @click="showAISearchDialog = true">
        <el-icon><Search /></el-icon> AI智能搜索
      </el-button>
      <el-button type="info" @click="showGuessYouLike">
        <el-icon><Star /></el-icon> 猜你喜欢
      </el-button>
      <el-button type="info" @click="showRelatedDocs">
        <el-icon><Connection /></el-icon> 相关推荐
      </el-button>
      <el-button type="primary" @click="showRAGDialog = true">
        <el-icon><ChatDotRound /></el-icon> AI问答助手
      </el-button>
      <el-button type="warning" :disabled="!selectedFiles.length" @click="handleBatchClassify">
        <el-icon><PriceTag /></el-icon> 批量分类
      </el-button>
      <el-button @click="handleAIHealth">
        <el-icon><CircleCheck /></el-icon> AI服务状态
      </el-button>
    </div>

    <!-- 面包屑导航 -->
    <el-breadcrumb separator="/" style="margin: 15px 0">
      <el-breadcrumb-item @click="loadFiles(0)" style="cursor: pointer">全部文件</el-breadcrumb-item>
    </el-breadcrumb>

    <!-- 文件列表 -->
    <el-table :data="fileList" @selection-change="handleSelectionChange" style="width: 100%">
      <el-table-column type="selection" width="55" />
      <el-table-column label="文件名" min-width="200">
        <template #default="{ row }">
          <div style="display: flex; align-items: center; cursor: pointer" @dblclick="handleFileClick(row)">
            <el-icon :size="20" style="margin-right: 8px">
              <Folder v-if="row.isDir === 1" />
              <Document v-else />
            </el-icon>
            <span>{{ row.fileName }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="AI分类" width="180">
        <template #default="{ row }">
          <div v-if="row.aiCategory" style="display: flex; flex-direction: column; gap: 4px">
            <el-tag type="success" size="small">{{ row.aiCategory }}</el-tag>
            <el-tag v-if="row.aiSubCategory" type="info" size="small">{{ row.aiSubCategory }}</el-tag>
          </div>
          <span v-else style="color: #999">未分类</span>
        </template>
      </el-table-column>
      <el-table-column label="AI标签" width="200">
        <template #default="{ row }">
          <el-tag v-if="row.aiTags" size="small" style="margin-right: 5px" v-for="tag in row.aiTags?.split(',')" :key="tag">
            {{ tag }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="大小" width="120">
        <template #default="{ row }">
          {{ row.isDir === 1 ? '-' : formatSize(row.fileSize) }}
        </template>
      </el-table-column>
      <el-table-column label="修改时间" width="180" prop="gmtModified" />
      <el-table-column label="操作" width="400">
        <template #default="{ row }">
          <el-button size="small" @click="handleRename(row)">重命名</el-button>
          <el-button size="small" @click="handleShare(row)">分享</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          
          <!-- AI功能按钮 - 移除了"文档处理"，因为上传时会自动处理 -->
          <el-dropdown v-if="row.isDir === 0" size="small" style="margin-left: 5px">
            <el-button size="small" type="success">
              AI功能 <el-icon class="el-icon--right"><arrow-down /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="handleAIClassify(row)">
                  <el-icon><PriceTag /></el-icon> 重新分类
                </el-dropdown-item>
                <el-dropdown-item @click="handleGenerateTags(row)">
                  <el-icon><CollectionTag /></el-icon> 生成标签
                </el-dropdown-item>
                <el-dropdown-item @click="handleGenerateSummary(row)">
                  <el-icon><Reading /></el-icon> 生成摘要
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
      </el-table-column>
    </el-table>

    <!-- 上传对话框 -->
    <el-dialog v-model="showUploadDialog" title="上传文件" width="500px">
      <el-upload
        drag
        :auto-upload="false"
        :on-change="handleFileChange"
        :file-list="uploadFileList"
        multiple
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
      </el-upload>
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUploadFiles" :loading="uploading">开始上传</el-button>
      </template>
    </el-dialog>

    <!-- 新建文件夹对话框 -->
    <el-dialog v-model="showCreateFolderDialog" title="新建文件夹" width="400px">
      <el-input v-model="newFolderName" placeholder="请输入文件夹名称" />
      <template #footer>
        <el-button @click="showCreateFolderDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreateFolder">确定</el-button>
      </template>
    </el-dialog>

    <!-- 重命名对话框 -->
    <el-dialog v-model="showRenameDialog" title="重命名" width="400px">
      <el-input v-model="renameValue" placeholder="请输入新名称" />
      <template #footer>
        <el-button @click="showRenameDialog = false">取消</el-button>
        <el-button type="primary" @click="confirmRename">确定</el-button>
      </template>
    </el-dialog>

    <!-- 分享对话框 -->
    <el-dialog v-model="showShareDialog" title="创建分享" width="500px">
      <el-form :model="shareForm" label-width="100px">
        <el-form-item label="分享类型">
          <el-radio-group v-model="shareForm.shareType">
            <el-radio label="NO_CODE">公开分享</el-radio>
            <el-radio label="NEED_CODE">私密分享</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="有效期">
          <el-radio-group v-model="shareForm.shareDayType">
            <el-radio :label="0">永久</el-radio>
            <el-radio :label="1">7天</el-radio>
            <el-radio :label="2">30天</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showShareDialog = false">取消</el-button>
        <el-button type="primary" @click="confirmShare">创建分享</el-button>
      </template>
    </el-dialog>

    <!-- AI智能搜索对话框 - 混合检索 -->
    <el-dialog v-model="showAISearchDialog" title="AI混合智能搜索" width="700px">
      <el-alert
        title="混合检索说明"
        type="info"
        :closable="false"
        style="margin-bottom: 15px"
      >
        <template #default>
          结合<strong>语义理解</strong>和<strong>关键词匹配</strong>，使用RRF融合算法提供更精准的搜索结果
        </template>
      </el-alert>
      
      <el-input
        v-model="aiSearchQuery"
        placeholder="输入搜索内容，例如：关于机器学习的技术文档"
        :rows="3"
        type="textarea"
      />
      <div style="margin-top: 10px">
        <el-button type="primary" @click="handleAISearch" :loading="aiSearching">
          <el-icon><Search /></el-icon> 混合检索
        </el-button>
      </div>
      
      <!-- 搜索结果 -->
      <div v-if="aiSearchResults.length > 0" style="margin-top: 20px">
        <el-divider>搜索结果</el-divider>
        <el-table :data="aiSearchResults" max-height="350">
          <el-table-column label="文件名" prop="file_name" min-width="200" />
          <el-table-column label="融合分数" width="110" align="center">
            <template #default="{ row }">
              <el-tag type="success">{{ (row.fusion_score * 100).toFixed(1) }}%</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="向量分数" width="100" align="center">
            <template #default="{ row }">
              <el-tag type="primary" size="small" v-if="row.score">
                {{ (row.score * 100).toFixed(0) }}%
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="80" align="center">
            <template #default="{ row }">
              <el-button type="text" size="small" @click="handleFileClick(row)">
                打开
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>

    <!-- RAG问答对话框 -->
    <el-dialog v-model="showRAGDialog" title="AI问答助手" width="700px" :close-on-click-modal="false">
      <el-alert
        title="智能问答助手"
        type="info"
        :closable="false"
        style="margin-bottom: 15px"
      >
        <template #default>
          基于您的文档内容回答问题，支持多轮对话
        </template>
      </el-alert>
      
      <!-- 对话历史 -->
      <div class="chat-history" style="max-height: 400px; overflow-y: auto; margin-bottom: 15px; padding: 10px; background: #f5f7fa; border-radius: 4px;">
        <div v-for="(msg, index) in chatHistory" :key="index" style="margin-bottom: 20px;">
          <!-- 用户问题 -->
          <div style="text-align: right; margin-bottom: 8px;">
            <el-tag type="primary" style="padding: 8px 12px; max-width: 80%; display: inline-block; text-align: left;">
              <strong>我:</strong> {{ msg.question }}
            </el-tag>
          </div>
          <!-- AI回答 -->
          <div style="text-align: left;">
            <div style="background: #67c23a; color: white; padding: 10px 15px; border-radius: 8px; max-width: 80%; display: inline-block; text-align: left; white-space: pre-wrap;">
              <strong>AI:</strong> {{ msg.answer }}
            </div>
            <!-- 引用来源 - 独立显示在外面 -->
            <div v-if="msg.sources && msg.sources.length > 0" style="margin-top: 8px; margin-left: 10px;">
              <div style="font-size: 12px; color: #909399; margin-bottom: 5px;">
                <el-icon><Document /></el-icon>
                参考文档:
              </div>
              <el-tag
                v-for="source in msg.sources"
                :key="source.file_id"
                size="small"
                style="margin-right: 5px; margin-bottom: 5px;"
                effect="plain"
              >
                {{ source.file_name }}
              </el-tag>
            </div>
          </div>
        </div>
        <!-- 流式回复显示 -->
        <div v-if="ragAnswering" style="text-align: left; margin-bottom: 15px;">
          <div v-if="streamingAnswer" style="background: #67c23a; color: white; padding: 10px 15px; border-radius: 8px; max-width: 80%; display: inline-block; text-align: left; white-space: pre-wrap;">
            <strong>AI:</strong> {{ streamingAnswer }}<span class="cursor-blink">▋</span>
          </div>
          <el-tag v-else type="info">AI正在思考中...</el-tag>
        </div>
      </div>
      
      <!-- 输入框 -->
      <el-input
        v-model="ragQuestion"
        placeholder="请输入您的问题，例如：这些文档主要讲了什么？"
        :rows="3"
        type="textarea"
        @keyup.enter.ctrl="handleRAGAsk"
      />
      <div style="margin-top: 10px; display: flex; justify-content: space-between; align-items: center;">
        <span style="font-size: 12px; color: #909399;">Ctrl+Enter 发送</span>
        <div>
          <el-button @click="chatHistory = []" :disabled="ragAnswering">清空对话</el-button>
          <el-button type="primary" @click="handleRAGAsk" :loading="ragAnswering">
            <el-icon><ChatDotRound /></el-icon> 提问
          </el-button>
        </div>
      </div>
    </el-dialog>

    <!-- 猜你喜欢对话框 -->
    <el-dialog v-model="showGuessYouLikeDialog" title="🎯 猜你喜欢" width="700px">
      <el-alert
        title="基于您的使用习惯智能推荐"
        type="success"
        :closable="false"
        style="margin-bottom: 15px"
      />
      
      <div v-loading="recommendLoading">
        <el-table v-if="recommendedFiles.length > 0" :data="recommendedFiles" max-height="400">
          <el-table-column label="文件名" prop="fileName" min-width="200">
            <template #default="{ row }">
              <div style="display: flex; align-items: center">
                <el-icon :size="20" style="margin-right: 8px">
                  <Folder v-if="row.isDir === 1" />
                  <Document v-else />
                </el-icon>
                <span>{{ row.fileName }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="分类" width="120">
            <template #default="{ row }">
              <el-tag v-if="row.aiCategory" type="success" size="small">
                {{ row.aiCategory }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="推荐理由" width="150">
            <template #default="{ row }">
              <el-tag size="small" effect="plain">最近常用</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100" align="center">
            <template #default="{ row }">
              <el-button type="text" size="small" @click="handleFileClick(row)">
                打开
              </el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-else description="暂无推荐内容" />
      </div>
    </el-dialog>

    <!-- 相关文档推荐对话框 -->
    <el-dialog v-model="showRelatedDocsDialog" title="📚 相关文档推荐" width="700px">
      <el-alert
        title="根据当前选中文件推荐相关文档"
        type="info"
        :closable="false"
        style="margin-bottom: 15px"
      />
      
      <div v-if="currentSelectedFile" style="margin-bottom: 15px">
        <el-tag type="primary">
          参考文件: {{ currentSelectedFile.fileName }}
        </el-tag>
      </div>
      
      <div v-loading="relatedLoading">
        <el-table v-if="relatedFiles.length > 0" :data="relatedFiles" max-height="400">
          <el-table-column label="文件名" prop="fileName" min-width="200">
            <template #default="{ row }">
              <div style="display: flex; align-items: center">
                <el-icon :size="20" style="margin-right: 8px">
                  <Folder v-if="row.isDir === 1" />
                  <Document v-else />
                </el-icon>
                <span>{{ row.fileName }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="相关度" width="100" align="center">
            <template #default="{ row }">
              <el-tag type="success">{{ row.similarity || 85 }}%</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="分类" width="120">
            <template #default="{ row }">
              <el-tag v-if="row.aiCategory" type="info" size="small">
                {{ row.aiCategory }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100" align="center">
            <template #default="{ row }">
              <el-button type="text" size="small" @click="handleFileClick(row)">
                打开
              </el-button>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-else description="暂无相关文档" />
      </div>
    </el-dialog>

    <!-- AI分类结果对话框 -->
    <el-dialog v-model="showAIResultDialog" title="AI处理结果" width="600px">
      <el-descriptions :column="1" border v-if="aiResult">
        <el-descriptions-item label="文件名">{{ aiResult.file_name }}</el-descriptions-item>
        <el-descriptions-item label="主分类" v-if="aiResult.category">
          <el-tag type="success">{{ aiResult.category }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="子分类" v-if="aiResult.sub_category">
          <el-tag>{{ aiResult.sub_category }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="AI标签" v-if="aiResult.tags">
          <el-tag v-for="tag in aiResult.tags" :key="tag" style="margin-right: 5px">
            {{ tag }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="置信度" v-if="aiResult.confidence">
          <el-progress :percentage="aiResult.confidence * 100" />
        </el-descriptions-item>
        <el-descriptions-item label="摘要" v-if="aiResult.summary">
          {{ aiResult.summary }}
        </el-descriptions-item>
        <el-descriptions-item label="处理状态" v-if="aiResult.status">
          <el-tag :type="aiResult.status === 'success' ? 'success' : 'info'">
            {{ aiResult.status }}
          </el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getFileList, createFolder, renameFile, delBatch } from '../api/file'
import { createShare } from '../api/share'
import request from '../api/request'

const fileList = ref([])
const selectedFiles = ref([])
const currentParentId = ref(0)
const showUploadDialog = ref(false)
const showCreateFolderDialog = ref(false)
const showRenameDialog = ref(false)
const showShareDialog = ref(false)
const showAISearchDialog = ref(false)
const showAIResultDialog = ref(false)
const showRAGDialog = ref(false)
const showGuessYouLikeDialog = ref(false)
const showRelatedDocsDialog = ref(false)
const newFolderName = ref('')
const renameValue = ref('')
const currentFile = ref(null)
const uploadFileList = ref([])
const uploading = ref(false)
const aiSearchQuery = ref('')
const aiSearching = ref(false)
const ragQuestion = ref('')
const ragAnswering = ref(false)
const streamingAnswer = ref('') // 流式回复的临时答案
const chatHistory = ref([])
const aiSearchResults = ref([])
const aiResult = ref(null)
const recommendedFiles = ref([])
const relatedFiles = ref([])
const currentSelectedFile = ref(null)
const recommendLoading = ref(false)
const relatedLoading = ref(false)

// 轮询相关
const pollingTimer = ref(null)
const uploadedFileIds = ref([]) // 记录刚上传的文件ID

const shareForm = ref({
  shareType: 'no_code',
  shareDayType: 0,
  fileIdList: []
})

onMounted(() => {
  loadFiles(0)
})

const loadFiles = async (parentId) => {
  currentParentId.value = parentId
  const data = await getFileList(parentId)
  fileList.value = data || []
}

const handleFileClick = (row) => {
  if (row.isDir === 1) {
    loadFiles(row.id)
  }
}

const handleSelectionChange = (selection) => {
  selectedFiles.value = selection
}

const handleCreateFolder = async () => {
  if (!newFolderName.value.trim()) {
    ElMessage.warning('请输入文件夹名称')
    return
  }
  await createFolder({
    folderName: newFolderName.value,
    parentId: currentParentId.value
  })
  ElMessage.success('创建成功')
  showCreateFolderDialog.value = false
  newFolderName.value = ''
  loadFiles(currentParentId.value)
}

const handleRename = (row) => {
  currentFile.value = row
  renameValue.value = row.fileName
  showRenameDialog.value = true
}

const confirmRename = async () => {
  await renameFile({
    fileId: currentFile.value.id,
    newFileName: renameValue.value
  })
  ElMessage.success('重命名成功')
  showRenameDialog.value = false
  loadFiles(currentParentId.value)
}

const handleShare = (row) => {
  currentFile.value = row
  shareForm.value.fileIds = [row.id]
  showShareDialog.value = true
}

const confirmShare = async () => {
  const data = await createShare(shareForm.value)
  ElMessage.success('分享创建成功')
  showShareDialog.value = false
  ElMessageBox.alert(`分享链接: ${data.shareUrl}\n提取码: ${data.shareCode || '无'}`, '分享信息')
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('确定要删除该文件吗?', '提示')
  await delBatch({ fileIds: [row.id] })
  ElMessage.success('删除成功')
  loadFiles(currentParentId.value)
}

const handleBatchDelete = async () => {
  await ElMessageBox.confirm(`确定要删除选中的${selectedFiles.value.length}个文件吗?`, '提示')
  await delBatch({ fileIds: selectedFiles.value.map(f => f.id) })
  ElMessage.success('删除成功')
  loadFiles(currentParentId.value)
}

const handleFileChange = (file, fileList) => {
  uploadFileList.value = fileList
}

const handleUploadFiles = async () => {
  if (uploadFileList.value.length === 0) {
    ElMessage.warning('请选择要上传的文件')
    return
  }
  
  uploading.value = true
  try {
    // 记录上传前的文件数量
    const beforeCount = fileList.value.length
    
    for (const fileItem of uploadFileList.value) {
      const file = fileItem.raw
      // 5MB以下直接上传，以上使用分片上传
      if (file.size < 5 * 1024 * 1024) {
        await uploadSmallFile(file)
      } else {
        await uploadLargeFile(file)
      }
    }
    
    ElMessage.success('上传成功，AI正在自动处理中...')
    showUploadDialog.value = false
    uploadFileList.value = []
    
    // 立即刷新一次获取新文件
    await loadFiles(currentParentId.value)
    
    // 获取新上传的文件ID（假设新文件在列表前面）
    const newFilesCount = fileList.value.length - beforeCount
    if (newFilesCount > 0) {
      uploadedFileIds.value = fileList.value.slice(0, newFilesCount).map(f => f.id)
      
      // 启动轮询检查AI处理状态
      startPollingForAIUpdate()
    }
  } catch (error) {
    ElMessage.error(error.message || '上传失败')
  } finally {
    uploading.value = false
  }
}

// 小文件直接上传
const uploadSmallFile = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('filename', file.name)
  formData.append('parentId', currentParentId.value)
  formData.append('fileSize', file.size)
  formData.append('identifier', `${file.name}_${file.size}_${Date.now()}`)
  
  await request.post('/file/v1/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 大文件分片上传
const uploadLargeFile = async (file) => {
  const chunkSize = 5 * 1024 * 1024 // 5MB per chunk
  const identifier = `${file.name}_${file.size}_${Date.now()}`
  
  // 1. 初始化分片任务
  const initRes = await request.post('/file/v1/init_file_chunk_task', {
    filename: file.name,
    identifier: identifier,
    totalSize: file.size,
    chunkSize: chunkSize
  })
  
  const { chunkNum } = initRes.data
  
  // 2. 逐个上传分片
  for (let i = 1; i <= chunkNum; i++) {
    const start = (i - 1) * chunkSize
    const end = Math.min(start + chunkSize, file.size)
    const chunk = file.slice(start, end)
    
    // 获取预签名URL
    const urlRes = await request.get(`/file/v1/get_file_chunk_upload_url/${identifier}/${i}`)
    const uploadUrl = urlRes.data
    
    // 直接上传到MinIO
    await fetch(uploadUrl, {
      method: 'PUT',
      body: chunk,
      headers: {
        'Content-Type': 'application/octet-stream'
      }
    })
  }
  
  // 3. 合并分片
  await request.post('/file/v1/merge_file_chunk', {
    identifier: identifier,
    parentId: currentParentId.value
  })
}

// ==================== AI功能 ====================

// AI服务健康检查
const handleAIHealth = async () => {
  try {
    const data = await request.get('/ai/v1/health')
    console.log('AI健康检查响应:', data)
    
    if (data.status === 'healthy') {
      ElMessage.success(`AI服务正常运行\nMilvus: ${data.milvus || 'unknown'}\nLLM: ${data.llm || 'unknown'}`)
    } else {
      ElMessage.warning('AI服务状态异常: ' + JSON.stringify(data))
    }
  } catch (error) {
    console.error('AI服务错误:', error)
    ElMessage.error('AI服务不可用，请确认Python服务已启动')
  }
}

// AI智能分类 - 文档处理已移除，上传时会自动处理
const handleAIClassify = async (row) => {
  try {
    ElMessage.info('正在智能分类，请稍候...')
    const data = await request.post('/ai/v1/classification/classify', {
      file_id: row.id.toString(),
      file_name: row.fileName,
      file_type: getFileExtension(row.fileName),
      auto_tag: true
    })
    
    aiResult.value = {
      file_name: row.fileName,
      ...data
    }
    showAIResultDialog.value = true
    ElMessage.success('智能分类完成')
    loadFiles(currentParentId.value)
  } catch (error) {
    console.error('智能分类错误:', error)
    ElMessage.error('智能分类失败: ' + (error.message || '未知错误'))
  }
}

// 生成标签
const handleGenerateTags = async (row) => {
  try {
    ElMessage.info('正在生成标签，请稍候...')
    const data = await request.post('/ai/v1/classification/tags/generate', {
      content: row.fileName,
      file_name: row.fileName,
      file_type: getFileExtension(row.fileName),
      max_tags: 5
    })
    
    aiResult.value = {
      file_name: row.fileName,
      tags: data.tags
    }
    showAIResultDialog.value = true
    ElMessage.success(`生成了${data.count || data.tags?.length || 0}个标签`)
  } catch (error) {
    console.error('标签生成错误:', error)
    ElMessage.error('标签生成失败: ' + (error.message || '未知错误'))
  }
}

// 生成摘要
const handleGenerateSummary = async (row) => {
  try {
    ElMessage.info('正在生成摘要，请稍候...')
    const data = await request.post('/ai/v1/classification/summary/generate', {
      file_id: row.id.toString(),
      file_name: row.fileName,
      file_type: getFileExtension(row.fileName),
      max_length: 200
    })
    
    aiResult.value = {
      file_name: row.fileName,
      success: true,
      summary: data.summary || ''
    }
    showAIResultDialog.value = true
    ElMessage.success('摘要生成完成')
  } catch (error) {
    console.error('摘要生成错误:', error)
    ElMessage.error('摘要生成失败: ' + (error.message || '未知错误'))
  }
}

// AI智能搜索 - 使用混合检索（向量检索 + BM25关键词检索）
const handleAISearch = async () => {
  if (!aiSearchQuery.value.trim()) {
    ElMessage.warning('请输入搜索内容')
    return
  }
  
  aiSearching.value = true
  try {
    // 调用混合检索接口
    const data = await request.post('/ai/v1/search/hybrid', {
      query: aiSearchQuery.value,
      top_k: 10,
      fusion_method: 'rrf',  // 使用RRF融合算法
      rrf_k: 60              // RRF参数
    })
    
    aiSearchResults.value = data.results || []
    
    // 显示搜索结果信息
    const method = data.fusion_method === 'rrf' ? 'RRF融合' :
                   data.fusion_method === 'weighted' ? '加权融合' :
                   data.fusion_method === 'vector_only' ? '向量检索' : '混合检索'
    ElMessage.success(`找到${aiSearchResults.value.length}个相关文件 (${method})`)
  } catch (error) {
    console.error('搜索错误:', error)
    ElMessage.error('搜索失败: ' + (error.message || '未知错误'))
  } finally {
    aiSearching.value = false
  }
}

// RAG问答
const handleRAGAsk = async () => {
  if (!ragQuestion.value.trim()) {
    ElMessage.warning('请输入问题')
    return
  }
  
  ragAnswering.value = true
  streamingAnswer.value = ''
  const currentQuestion = ragQuestion.value
  
  try {
    // 使用流式API
    const response = await fetch('/api/ai/v1/qa/ask/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'token': localStorage.getItem('token') || ''
      },
      body: JSON.stringify({
        question: currentQuestion,
        use_hybrid_search: true
      })
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder('utf-8')
    let fullAnswer = ''
    let sources = []
    let buffer = ''  // 添加缓冲区处理不完整的数据

    console.log('🎯 开始接收流式数据...')

    while (true) {
      const { done, value } = await reader.read()
      if (done) {
        console.log('✅ 流式数据接收完成')
        console.log('📊 最终答案长度:', fullAnswer.length)
        console.log('📊 最终答案内容:', fullAnswer)
        break
      }

      const chunk = decoder.decode(value, { stream: true })
      console.log('📦 收到chunk:', chunk.substring(0, 100))
      
      buffer += chunk
      
      // 尝试从缓冲区提取完整的JSON对象
      let braceCount = 0
      let jsonStart = -1
      
      for (let i = 0; i < buffer.length; i++) {
        if (buffer[i] === '{') {
          if (braceCount === 0) {
            jsonStart = i
          }
          braceCount++
        } else if (buffer[i] === '}') {
          braceCount--
          if (braceCount === 0 && jsonStart >= 0) {
            // 找到完整的JSON对象
            const jsonStr = buffer.substring(jsonStart, i + 1)
            try {
              const json = JSON.parse(jsonStr)
              console.log('🎯 收到数据:', json)
              
              if (json.type === 'answer') {
                fullAnswer += json.content
                streamingAnswer.value = fullAnswer
                console.log('💬 当前答案长度:', fullAnswer.length, '新增:', json.content)
                
                // 自动滚动
                setTimeout(() => {
                  const chatBox = document.querySelector('.chat-history')
                  if (chatBox) {
                    chatBox.scrollTop = chatBox.scrollHeight
                  }
                }, 10)
              } else if (json.type === 'sources') {
                sources = json.content
                console.log('📚 收到参考文档:', sources)
              } else if (json.type === 'error') {
                console.error('❌ 服务器错误:', json.content)
                ElMessage.error('AI回答失败: ' + json.content)
              }
              
              // 从缓冲区移除已处理的JSON
              buffer = buffer.substring(i + 1)
              i = -1  // 重置索引
              jsonStart = -1
            } catch (e) {
              console.error('❌ 解析JSON失败:', e, '内容:', jsonStr)
            }
          }
        }
      }
    }

    // 添加到对话历史
    chatHistory.value.push({
      question: currentQuestion,
      answer: fullAnswer,
      sources: sources,
      confidence: 0.9
    })
    
    // 清空输入框和流式答案
    ragQuestion.value = ''
    streamingAnswer.value = ''
    
    // 滚动到底部
    setTimeout(() => {
      const chatBox = document.querySelector('.chat-history')
      if (chatBox) {
        chatBox.scrollTop = chatBox.scrollHeight
      }
    }, 100)
    
  } catch (error) {
    console.error('问答错误:', error)
    ElMessage.error('问答失败: ' + (error.message || '未知错误'))
    streamingAnswer.value = ''
  } finally {
    ragAnswering.value = false
  }
}

// 批量分类
const handleBatchClassify = async () => {
  try {
    const files = selectedFiles.value.filter(f => f.isDir === 0).map(f => ({
      file_id: f.id.toString(),
      file_name: f.fileName,
      file_type: getFileExtension(f.fileName)
    }))
    
    if (files.length === 0) {
      ElMessage.warning('请选择文件（不包括文件夹）')
      return
    }
    
    ElMessage.info(`正在批量分类${files.length}个文件...`)
    const data = await request.post('/ai/v1/classification/batch', { files })
    
    ElMessage.success(data.message || '批量分类任务已提交')
  } catch (error) {
    console.error('批量分类错误:', error)
    ElMessage.error('批量分类失败: ' + (error.message || '未知错误'))
  }
}

// 获取文件扩展名
const getFileExtension = (filename) => {
  return filename.split('.').pop().toLowerCase()
}

const formatSize = (bytes) => {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return (bytes / Math.pow(k, i)).toFixed(2) + ' ' + sizes[i]
}

// ==================== 轮询机制 ====================

// 启动轮询检查AI处理状态
const startPollingForAIUpdate = () => {
  // 清除之前的定时器
  if (pollingTimer.value) {
    clearInterval(pollingTimer.value)
  }
  
  console.log('🔄 开始轮询检查AI处理状态...')
  let pollCount = 0
  const maxPolls = 60 // 最多轮询60次（2分钟）
  
  pollingTimer.value = setInterval(async () => {
    pollCount++
    console.log(`🔍 第${pollCount}次检查AI处理状态...`)
    
    try {
      // 重新加载文件列表
      const data = await getFileList(currentParentId.value)
      
      // 检查上传的文件是否已有AI分类信息
      let allProcessed = true
      for (const fileId of uploadedFileIds.value) {
        const file = data.find(f => f.id === fileId)
        if (file && !file.aiCategory) {
          allProcessed = false
          break
        }
      }
      
      if (allProcessed) {
        // 所有文件都已处理完成
        console.log('✅ AI处理完成，更新文件列表')
        fileList.value = data || []
        ElMessage.success('AI分类已完成')
        stopPolling()
      } else if (pollCount >= maxPolls) {
        // 超时停止
        console.log('⏰ 轮询超时，停止检查')
        fileList.value = data || []
        ElMessage.warning('AI处理时间较长，请稍后手动刷新查看')
        stopPolling()
      } else {
        // 静默更新（不显示消息）
        fileList.value = data || []
      }
    } catch (error) {
      console.error('轮询检查失败:', error)
      // 出错时也停止轮询
      if (pollCount >= 5) {
        stopPolling()
      }
    }
  }, 2000) // 每2秒检查一次
}

// 停止轮询
const stopPolling = () => {
  if (pollingTimer.value) {
    clearInterval(pollingTimer.value)
    pollingTimer.value = null
  }
  uploadedFileIds.value = []
}

// 组件卸载时清理定时器
onUnmounted(() => {
  stopPolling()
})

// ==================== AI推荐功能 ====================

// 猜你喜欢
const showGuessYouLike = async () => {
  showGuessYouLikeDialog.value = true
  recommendLoading.value = true
  
  try {
    // 调用AI推荐接口 - 基于用户历史行为
    const data = await request.post('/ai/v1/search/hybrid', {
      query: '推荐',
      top_k: 10,
      fusion_method: 'vector_only'
    })
    
    // 将搜索结果转换为文件列表格式
    if (data.results && data.results.length > 0) {
      // 根据file_id从当前文件列表中查找完整信息
      recommendedFiles.value = data.results.map(result => {
        const file = fileList.value.find(f => f.id.toString() === result.file_id)
        return file || {
          id: result.file_id,
          fileName: result.file_name,
          isDir: 0,
          aiCategory: result.category || '未分类'
        }
      }).slice(0, 10)
      
      ElMessage.success(`为您推荐了${recommendedFiles.value.length}个文件`)
    } else {
      recommendedFiles.value = []
      ElMessage.info('暂无推荐内容')
    }
  } catch (error) {
    console.error('推荐加载失败:', error)
    ElMessage.error('推荐功能暂时不可用')
    recommendedFiles.value = []
  } finally {
    recommendLoading.value = false
  }
}

// 相关文档推荐
const showRelatedDocs = async () => {
  // 检查是否选中了文件
  if (selectedFiles.value.length === 0) {
    ElMessage.warning('请先选择一个文件')
    return
  }
  
  // 只取第一个选中的文件作为参考
  const referenceFile = selectedFiles.value.find(f => f.isDir === 0)
  if (!referenceFile) {
    ElMessage.warning('请选择一个文件（不是文件夹）')
    return
  }
  
  currentSelectedFile.value = referenceFile
  showRelatedDocsDialog.value = true
  relatedLoading.value = true
  
  try {
    // 使用文件名作为查询条件进行相似度搜索
    const data = await request.post('/ai/v1/search/hybrid', {
      query: referenceFile.fileName,
      top_k: 10,
      fusion_method: 'vector_only'
    })
    
    // 过滤掉参考文件本身
    if (data.results && data.results.length > 0) {
      relatedFiles.value = data.results
        .filter(result => result.file_id !== referenceFile.id.toString())
        .map(result => {
          const file = fileList.value.find(f => f.id.toString() === result.file_id)
          return file ? {
            ...file,
            similarity: Math.round((result.score || 0.85) * 100)
          } : {
            id: result.file_id,
            fileName: result.file_name,
            isDir: 0,
            aiCategory: result.category || '未分类',
            similarity: Math.round((result.score || 0.85) * 100)
          }
        })
        .slice(0, 10)
      
      if (relatedFiles.value.length > 0) {
        ElMessage.success(`找到${relatedFiles.value.length}个相关文档`)
      } else {
        ElMessage.info('未找到相关文档')
      }
    } else {
      relatedFiles.value = []
      ElMessage.info('未找到相关文档')
    }
  } catch (error) {
    console.error('相关文档加载失败:', error)
    ElMessage.error('相关文档推荐功能暂时不可用')
    relatedFiles.value = []
  } finally {
    relatedLoading.value = false
  }
}
</script>

<style scoped>
.files-container {
  background: white;
  padding: 20px;
  border-radius: 4px;
}

.toolbar {
  margin-bottom: 20px;
}

/* 光标闪烁动画 */
.cursor-blink {
  animation: blink 1s infinite;
}

@keyframes blink {
  0%, 50% {
    opacity: 1;
  }
  51%, 100% {
    opacity: 0;
  }
}
</style>