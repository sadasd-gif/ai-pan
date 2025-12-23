<template>
  <div class="share-view-container">
    <el-card class="share-card">
      <template #header>
        <h3>{{ shareInfo?.shareName || '分享文件' }}</h3>
      </template>
      
      <!-- 需要提取码 -->
      <div v-if="needCode && !shareToken" class="code-input">
        <el-input 
          v-model="shareCode" 
          placeholder="请输入提取码" 
          style="width: 300px; margin-right: 10px"
        />
        <el-button type="primary" @click="handleCheckCode">提交</el-button>
      </div>

      <!-- 文件列表 -->
      <el-table v-else :data="fileList" style="width: 100%">
        <el-table-column label="文件名" prop="fileName" min-width="300" />
        <el-table-column label="大小" width="120">
          <template #default="{ row }">
            {{ formatSize(row.fileSize) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="handleTransfer(row)">保存到我的网盘</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'
import { visitShare, checkShareCode, getShareDetail, transferShareFile } from '../api/share'

const userStore = useUserStore()

const route = useRoute()
const shareInfo = ref(null)
const needCode = ref(false)
const shareCode = ref('')
const shareToken = ref('')
const fileList = ref([])
const shareRootFiles = ref([])
const userRootFolderId = ref(null)

onMounted(async () => {
  try {
    const shareId = route.params.id
    const data = await visitShare(shareId)
    shareInfo.value = data
    needCode.value = data.shareType === 'NEED_CODE'
    
    if (!needCode.value) {
      // 公开分享，直接使用返回的token
      shareToken.value = data.shareToken
      localStorage.setItem('shareToken', data.shareToken)
      await loadShareDetail()
    }
  } catch (error) {
    console.error('访问分享失败:', error)
    ElMessage.error('访问分享失败，请检查链接是否正确')
  }
})

const handleCheckCode = async () => {
  try {
    const data = await checkShareCode({
      shareId: route.params.id,
      shareCode: shareCode.value
    })
    shareToken.value = data
    localStorage.setItem('shareToken', data)
    await loadShareDetail()
    ElMessage.success('验证成功')
  } catch (error) {
    console.error('验证失败:', error)
  }
}

const loadShareDetail = async () => {
  try {
    // 获取分享详情，里面包含分享的根文件列表
    const data = await getShareDetail()
    shareInfo.value = { ...shareInfo.value, ...data }
    fileList.value = data.fileDTOList || []
  } catch (error) {
    console.error('加载分享详情失败:', error)
    ElMessage.error('加载分享详情失败')
  }
}

const handleTransfer = async (row) => {
  try {
    const token = localStorage.getItem('token')
    if (!token) {
      ElMessage.warning('请先登录后再保存文件')
      return
    }
    
    // 获取用户信息（包含rootFileId）
    if (!userStore.userInfo) {
      await userStore.fetchUserInfo()
    }
    
    if (!userStore.userInfo || !userStore.userInfo.rootFileId) {
      ElMessage.error('获取用户信息失败，请重新登录')
      return
    }
    
    await transferShareFile({
      fileIds: [row.id],
      parentId: userStore.userInfo.rootFileId  // 使用用户的根文件夹ID
    })
    ElMessage.success('文件已保存到"全部文件夹"')
  } catch (error) {
    console.error('保存失败:', error)
  }
}

const formatSize = (bytes) => {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return (bytes / Math.pow(k, i)).toFixed(2) + ' ' + sizes[i]
}
</script>

<style scoped>
.share-view-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: #f0f2f5;
  padding: 20px;
}

.share-card {
  width: 100%;
  max-width: 1200px;
}

.code-input {
  text-align: center;
  padding: 40px 0;
}
</style>