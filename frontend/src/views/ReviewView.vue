<template>
  <section class="main-card">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-select v-model="status" style="width: 160px" @change="loadList">
          <el-option label="待审核" value="pending" />
          <el-option label="已上架" value="approved" />
          <el-option label="已驳回" value="rejected" />
          <el-option label="全部状态" value="" />
        </el-select>
      </div>
      <div class="toolbar-right"><el-button :icon="Refresh" @click="loadList">刷新</el-button></div>
    </div>
    <el-table :data="rows" border>
      <el-table-column prop="name" label="模块名称" min-width="150" show-overflow-tooltip />
      <el-table-column prop="developer_name" label="开发者" width="130" />
      <el-table-column prop="category_name" label="分类" width="120" />
      <el-table-column prop="current_version" label="版本" width="100" />
      <el-table-column label="状态" width="110">
        <template #default="{ row }"><el-tag class="status-tag" :type="statusMap[row.status]?.type">{{ statusMap[row.status]?.text }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="summary" label="摘要" min-width="240" show-overflow-tooltip />
      <el-table-column label="操作" width="260" fixed="right">
        <template #default="{ row }">
          <el-button :icon="View" @click="openDetail(row)">详情</el-button>
          <el-button :icon="CircleCheck" type="success" :disabled="row.status !== 'pending'" @click="openReview(row, 'approve')">通过</el-button>
          <el-button :icon="CircleClose" type="danger" :disabled="row.status !== 'pending'" @click="openReview(row, 'reject')">驳回</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="reviewVisible" :title="reviewForm.action === 'approve' ? '审核通过' : '审核驳回'" width="520px">
      <el-form ref="reviewFormRef" :model="reviewForm" :rules="reviewRules" label-position="top">
        <el-form-item :label="reviewForm.action === 'approve' ? '审核意见' : '驳回原因'" prop="message" :required="reviewForm.action === 'reject'">
          <el-input v-model="reviewForm.message" type="textarea" :rows="4" placeholder="请输入清晰的审核说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reviewVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitReview">确认</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="detailVisible" :title="detail?.name || '模块详情'" width="760px">
      <p class="detail-desc">{{ detail?.description }}</p>
      <el-table :data="detail?.versions || []" size="small">
        <el-table-column prop="version" label="版本" width="120" />
        <el-table-column prop="release_notes" label="发布说明" min-width="240" show-overflow-tooltip />
        <el-table-column prop="compatibility" label="兼容性" min-width="220" show-overflow-tooltip />
      </el-table>
    </el-dialog>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { CircleCheck, CircleClose, Refresh, View } from '@element-plus/icons-vue'
import { extensionApi } from '../api/market'
import { statusMap } from '../utils/format'

const status = ref('pending')
const rows = ref([])
const detail = ref(null)
const detailVisible = ref(false)
const reviewVisible = ref(false)
const reviewFormRef = ref()
const saving = ref(false)
const selected = ref(null)
const reviewForm = reactive({ action: 'approve', message: '' })
const reviewRules = {
  message: [
    {
      validator: (_rule, value, callback) => {
        if (reviewForm.action === 'reject' && !value) callback(new Error('请输入驳回原因'))
        else callback()
      },
      trigger: 'blur'
    }
  ]
}

const loadList = async () => {
  const result = await extensionApi.list({ status: status.value || undefined, page: 1, page_size: 100 })
  rows.value = result.items || []
}
const openDetail = async (row) => {
  detail.value = await extensionApi.detail(row.id)
  detailVisible.value = true
}
const openReview = (row, action) => {
  selected.value = row
  Object.assign(reviewForm, { action, message: action === 'approve' ? '符合发布要求，审核通过。' : '' })
  reviewVisible.value = true
}
const submitReview = async () => {
  await reviewFormRef.value.validate()
  saving.value = true
  try {
    await extensionApi.review(selected.value.id, reviewForm)
    ElMessage.success({ message: reviewForm.action === 'approve' ? '审核已通过' : '已驳回', grouping: true })
    reviewVisible.value = false
    await loadList()
  } finally {
    saving.value = false
  }
}
onMounted(loadList)
</script>

<style scoped>
.detail-desc {
  margin: 0 0 16px;
  color: var(--muted);
  line-height: 1.8;
}
</style>
