<template>
  <div class="share-container">
    <h3>我的分享</h3>
    <el-table :data="shareList" style="width: 100%; margin-top: 20px">
      <el-table-column label="分享名称" prop="shareName" min-width="200" />
      <el-table-column label="分享链接" min-width="300">
        <template #default="{ row }">
          <el-link :href="row.shareUrl" target="_blank">{{ row.shareUrl }}</el-link>
        </template>
      </el-table-column>
      <el-table-column label="提取码" width="120">
        <template #default="{ row }">
          {{ row.shareCode || '无' }}
        </template>
      </el-table-column>
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag v-if="row.shareStatus === 'used'" type="success">正常</el-tag>
          <el-tag v-else-if="row.shareStatus === 'expired'" type="info">已失效</el-tag>
          <el-tag v-else type="danger">已取消</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="创建时间" width="180" prop="gmtCreate" />
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" type="danger" @click="handleCancel(row)">取消分享</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getShareList, cancelShare } from '../api/share'

const shareList = ref([])

onMounted(() => {
  loadShareList()
})

const loadShareList = async () => {
  const data = await getShareList()
  shareList.value = data || []
}

const handleCancel = async (row) => {
  try {
    await ElMessageBox.confirm('确定要取消该分享吗?', '提示')
    await cancelShare({ shareIds: [row.id] })
    ElMessage.success('取消成功')
    await loadShareList()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消分享失败:', error)
    }
  }
}
</script>

<style scoped>
.share-container {
  background: white;
  padding: 20px;
  border-radius: 4px;
}
</style>