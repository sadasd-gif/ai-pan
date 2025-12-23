<template>
  <div class="profile-container">
    <el-card class="info-card">
      <template #header>
        <h3>个人信息</h3>
      </template>
      <el-descriptions :column="1" border>
        <el-descriptions-item label="用户名">{{ userInfo?.username }}</el-descriptions-item>
        <el-descriptions-item label="手机号">{{ userInfo?.phone }}</el-descriptions-item>
        <el-descriptions-item label="角色">{{ userInfo?.role }}</el-descriptions-item>
        <el-descriptions-item label="存储使用">
          <el-progress 
            :percentage="storagePercent" 
            :color="storagePercent > 80 ? '#f56c6c' : '#409eff'"
          />
          <div style="margin-top: 5px">
            {{ formatSize(storage?.usedSize) }} / {{ formatSize(storage?.totalSize) }}
          </div>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const userInfo = ref(null)
const storage = ref({ usedSize: 0, totalSize: 10737418240 })

const storagePercent = computed(() => {
  if (!storage.value.totalSize) return 0
  return Math.round((storage.value.usedSize / storage.value.totalSize) * 100)
})

onMounted(async () => {
  const data = await userStore.fetchUserInfo()
  userInfo.value = data
  // 从返回的数据中提取存储信息
  if (data && data.storageDTO) {
    storage.value = data.storageDTO
  }
  console.log('用户信息:', data)
  console.log('存储信息:', storage.value)
})

const formatSize = (bytes) => {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return (bytes / Math.pow(k, i)).toFixed(2) + ' ' + sizes[i]
}
</script>

<style scoped>
.profile-container {
  background: white;
  padding: 20px;
  border-radius: 4px;
}

.info-card {
  max-width: 800px;
}
</style>