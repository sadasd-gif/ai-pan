<template>
  <div class="recycle-container">
    <h3>回收站</h3>
    <el-table :data="recycleList" style="width: 100%; margin-top: 20px">
      <el-table-column type="selection" width="55" />
      <el-table-column label="文件名" prop="fileName" min-width="300" />
      <el-table-column label="大小" width="120">
        <template #default="{ row }">
          {{ formatSize(row.fileSize) }}
        </template>
      </el-table-column>
      <el-table-column label="删除时间" width="180" prop="delTime" />
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button size="small" type="primary" @click="handleRestore(row)">恢复</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">彻底删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getRecycleList, restoreRecycle, deleteRecycle } from '../api/recycle'

const recycleList = ref([])

onMounted(() => {
  loadRecycleList()
})

const loadRecycleList = async () => {
  const data = await getRecycleList()
  recycleList.value = data || []
}

const handleRestore = async (row) => {
  await ElMessageBox.confirm('确定要恢复该文件吗?', '提示')
  await restoreRecycle({ fileIds: [row.id] })
  ElMessage.success('恢复成功')
  loadRecycleList()
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm('文件将被彻底删除，无法恢复，确定继续吗?', '警告', {
    type: 'warning'
  })
  await deleteRecycle({ fileIds: [row.id] })
  ElMessage.success('删除成功')
  loadRecycleList()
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
.recycle-container {
  background: white;
  padding: 20px;
  border-radius: 4px;
}
</style>