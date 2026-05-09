<template>
  <section class="main-card market-page">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-input v-model.trim="query.keyword" clearable placeholder="搜索模块名称、标识或摘要" :prefix-icon="Search" style="width: 280px" @keyup.enter="loadList" />
        <el-select v-model="query.category_id" clearable placeholder="全部分类" style="width: 180px">
          <el-option v-for="item in categories" :key="item.id" :label="item.name" :value="item.id" />
        </el-select>
        <el-select v-model="query.status" placeholder="状态" style="width: 150px">
          <el-option label="已上架" value="approved" />
          <el-option label="待审核" value="pending" />
          <el-option label="草稿" value="draft" />
          <el-option label="已驳回" value="rejected" />
        </el-select>
      </div>
      <div class="toolbar-right">
        <el-button :icon="Search" type="primary" @click="loadList">查询</el-button>
        <el-button :icon="Refresh" @click="reset">重置</el-button>
      </div>
    </div>
    <div class="market-grid">
      <ExtensionCard v-for="item in extensions" :key="item.id" :item="item" @detail="openDetail" @install="installModule" />
    </div>
    <el-empty v-if="!extensions.length" description="暂无符合条件的模块" />
    <div class="pager">
      <el-pagination
        v-model:current-page="query.page"
        v-model:page-size="query.page_size"
        background
        layout="total, sizes, prev, pager, next"
        :page-sizes="[10, 20, 50]"
        :total="total"
        @current-change="loadList"
        @size-change="loadList"
      />
    </div>

    <el-dialog v-model="detailVisible" :title="detail?.name || '模块详情'" width="860px">
      <div v-if="detail" class="detail-layout">
        <section>
          <p class="summary-text">{{ detail.description }}</p>
          <div class="detail-metrics">
            <span>安装 {{ detail.install_count }}</span>
            <span>评分 {{ Number(detail.avg_rating || 0).toFixed(1) }}</span>
            <span>版本 {{ detail.current_version }}</span>
          </div>
          <h3>版本列表</h3>
          <el-table :data="detail.versions" size="small">
            <el-table-column prop="version" label="版本" width="110" />
            <el-table-column prop="release_notes" label="发布说明" min-width="220" show-overflow-tooltip />
            <el-table-column prop="compatibility" label="兼容性" min-width="200" show-overflow-tooltip />
          </el-table>
        </section>
        <aside>
          <h3>兼容性说明</h3>
          <div v-for="note in detail.compatibility_notes" :key="note.id" class="note-item">
            <strong>{{ note.platform }}</strong>
            <span>{{ note.version_range }}</span>
            <p>{{ note.note }}</p>
          </div>
          <h3>评分评论</h3>
          <div v-for="comment in detail.comments" :key="comment.id" class="comment-item">
            <el-rate :model-value="comment.rating" disabled size="small" />
            <p>{{ comment.content }}</p>
            <span>{{ comment.author_name }}</span>
          </div>
          <el-empty v-if="!detail.comments?.length" description="暂无评论" :image-size="80" />
        </aside>
      </div>
      <template #footer>
        <el-button v-if="detail?.status === 'approved'" :icon="Download" type="primary" @click="installModule(detail)">安装启用</el-button>
        <el-button v-if="detail?.status === 'approved'" :icon="ChatDotRound" @click="commentVisible = true">评分评论</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="commentVisible" title="提交评分评论" width="520px">
      <el-form ref="commentFormRef" :model="commentForm" :rules="commentRules" label-position="top">
        <el-form-item label="评分" prop="rating" required>
          <el-rate v-model="commentForm.rating" />
        </el-form-item>
        <el-form-item label="评论内容" prop="content" required>
          <el-input v-model="commentForm.content" type="textarea" :rows="4" placeholder="请输入真实使用反馈" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="commentVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitComment">提交</el-button>
      </template>
    </el-dialog>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { ChatDotRound, Download, Refresh, Search } from '@element-plus/icons-vue'
import ExtensionCard from '../components/ExtensionCard.vue'
import { categoryApi, extensionApi } from '../api/market'

const query = reactive({ keyword: '', status: 'approved', category_id: '', page: 1, page_size: 10 })
const categories = ref([])
const extensions = ref([])
const total = ref(0)
const detail = ref(null)
const detailVisible = ref(false)
const commentVisible = ref(false)
const commentFormRef = ref()
const saving = ref(false)
const commentForm = reactive({ rating: 5, content: '' })
const commentRules = {
  rating: [{ required: true, message: '请选择评分', trigger: 'change' }],
  content: [{ required: true, message: '请输入评论内容', trigger: 'blur' }]
}

const loadCategories = async () => {
  categories.value = await categoryApi.list()
}

const loadList = async () => {
  const params = { ...query, category_id: query.category_id || undefined }
  const result = await extensionApi.list(params)
  extensions.value = result.items || []
  total.value = result.total || 0
}

const reset = () => {
  Object.assign(query, { keyword: '', status: 'approved', category_id: '', page: 1, page_size: 10 })
  loadList()
}

const openDetail = async (item) => {
  detail.value = await extensionApi.detail(item.id)
  detailVisible.value = true
}

const installModule = async (item) => {
  await extensionApi.install(item.id, { environment: '企业内网' })
  ElMessage.success({ message: '安装成功', grouping: true })
  await loadList()
  if (detail.value?.id === item.id) detail.value = await extensionApi.detail(item.id)
}

const submitComment = async () => {
  await commentFormRef.value.validate()
  saving.value = true
  try {
    await extensionApi.comment(detail.value.id, commentForm)
    ElMessage.success({ message: '评论已提交', grouping: true })
    commentVisible.value = false
    commentForm.content = ''
    detail.value = await extensionApi.detail(detail.value.id)
    await loadList()
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  await Promise.all([loadCategories(), loadList()])
})
</script>

<style scoped>
.market-page {
  min-height: 620px;
}

.market-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.pager {
  display: flex;
  justify-content: flex-end;
  padding-top: 18px;
}

.detail-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  gap: 18px;
}

.summary-text {
  margin: 0 0 16px;
  color: var(--muted);
  line-height: 1.8;
}

.detail-metrics {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 18px;
}

.detail-metrics span,
.note-item,
.comment-item {
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #f8fbfb;
}

.detail-metrics span {
  padding: 8px 12px;
}

h3 {
  margin: 12px 0;
  font-size: 15px;
}

.note-item,
.comment-item {
  padding: 12px;
  margin-bottom: 10px;
}

.note-item span,
.comment-item span {
  display: block;
  margin-top: 6px;
  color: var(--muted);
  font-size: 12px;
}

.note-item p,
.comment-item p {
  margin: 8px 0 0;
  line-height: 1.6;
}

@media (max-width: 1180px) {
  .market-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .market-grid,
  .detail-layout {
    grid-template-columns: 1fr;
  }
}
</style>
