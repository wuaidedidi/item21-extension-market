<template>
  <section class="main-card">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-input v-model.trim="keyword" clearable :prefix-icon="Search" placeholder="搜索我的模块" style="width: 280px" @keyup.enter="loadList" />
      </div>
      <div class="toolbar-right">
        <el-button :icon="Plus" type="primary" @click="openCreate">发布模块</el-button>
        <el-button :icon="Refresh" @click="loadList">刷新</el-button>
      </div>
    </div>
    <el-table :data="visibleRows" border>
      <el-table-column prop="name" label="模块名称" min-width="150" show-overflow-tooltip />
      <el-table-column prop="category_name" label="分类" width="120" />
      <el-table-column prop="current_version" label="当前版本" width="110" />
      <el-table-column label="状态" width="110">
        <template #default="{ row }"><el-tag class="status-tag" :type="statusMap[row.status]?.type">{{ statusMap[row.status]?.text }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="install_count" label="安装数" width="90" />
      <el-table-column label="操作" width="360" fixed="right">
        <template #default="{ row }">
          <el-button :icon="Edit" @click="openEdit(row)">编辑</el-button>
          <el-button :icon="Upload" type="primary" @click="submit(row)">提交审核</el-button>
          <el-button :icon="Refresh" :disabled="row.status !== 'approved'" @click="openVersion(row)">发版本</el-button>
          <el-button :icon="Document" @click="openCompatibility(row)">兼容性</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="formVisible" :title="editing?.id ? '编辑模块' : '发布模块'" width="720px">
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
        <div class="form-grid">
          <el-form-item label="模块名称" prop="name" required>
            <el-input v-model.trim="form.name" placeholder="请输入模块名称" />
          </el-form-item>
          <el-form-item label="模块标识" prop="slug" required>
            <el-input v-model.trim="form.slug" :disabled="Boolean(editing?.id)" placeholder="如 workflow-boost" />
          </el-form-item>
          <el-form-item label="分类" prop="category_id" required>
            <el-select v-model="form.category_id" placeholder="请选择分类">
              <el-option v-for="item in categories" :key="item.id" :label="item.name" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="版本号" prop="current_version" required>
            <el-input v-model.trim="form.current_version" :disabled="Boolean(editing?.id)" placeholder="1.0.0" />
          </el-form-item>
        </div>
        <el-form-item label="摘要" prop="summary" required>
          <el-input v-model.trim="form.summary" placeholder="一句话说明模块价值" />
        </el-form-item>
        <el-form-item label="模块说明" prop="description" required>
          <el-input v-model="form.description" type="textarea" :rows="5" placeholder="说明使用场景、核心功能和注意事项" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveModule">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="versionVisible" title="发布新版本" width="560px">
      <el-form ref="versionFormRef" :model="versionForm" :rules="versionRules" label-position="top">
        <el-form-item label="版本号" prop="version" required><el-input v-model.trim="versionForm.version" placeholder="例如 1.2.1" /></el-form-item>
        <el-form-item label="发布说明" prop="release_notes" required><el-input v-model="versionForm.release_notes" type="textarea" :rows="4" /></el-form-item>
        <el-form-item label="兼容性说明" prop="compatibility" required><el-input v-model.trim="versionForm.compatibility" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="versionVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="publishVersion">发布</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="compatVisible" title="新增兼容性说明" width="560px">
      <el-form ref="compatFormRef" :model="compatForm" :rules="compatRules" label-position="top">
        <el-form-item label="平台" prop="platform" required><el-input v-model.trim="compatForm.platform" placeholder="Windows / macOS / Linux" /></el-form-item>
        <el-form-item label="版本范围" prop="version_range" required><el-input v-model.trim="compatForm.version_range" placeholder=">= 1.0.0" /></el-form-item>
        <el-form-item label="说明" prop="note" required><el-input v-model="compatForm.note" type="textarea" :rows="3" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="compatVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveCompatibility">保存</el-button>
      </template>
    </el-dialog>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Document, Edit, Plus, Refresh, Search, Upload } from '@element-plus/icons-vue'
import { categoryApi, extensionApi } from '../api/market'
import { useAuthStore } from '../stores/auth'
import { statusMap } from '../utils/format'

const auth = useAuthStore()
const keyword = ref('')
const rows = ref([])
const categories = ref([])
const formVisible = ref(false)
const versionVisible = ref(false)
const compatVisible = ref(false)
const saving = ref(false)
const editing = ref(null)
const formRef = ref()
const versionFormRef = ref()
const compatFormRef = ref()

const form = reactive({ name: '', slug: '', summary: '', description: '', category_id: '', current_version: '1.0.0' })
const versionForm = reactive({ version: '', release_notes: '', compatibility: '' })
const compatForm = reactive({ platform: '', version_range: '', note: '' })
const required = (message) => ({ required: true, message, trigger: 'blur' })
const rules = {
  name: [required('请输入模块名称')],
  slug: [required('请输入模块标识')],
  summary: [required('请输入摘要')],
  description: [required('请输入模块说明')],
  category_id: [{ required: true, message: '请选择分类', trigger: 'change' }],
  current_version: [required('请输入版本号')]
}
const versionRules = { version: [required('请输入版本号')], release_notes: [required('请输入发布说明')], compatibility: [required('请输入兼容性说明')] }
const compatRules = { platform: [required('请输入平台')], version_range: [required('请输入版本范围')], note: [required('请输入说明')] }

const visibleRows = computed(() => rows.value.filter((row) => auth.role === 'admin' || row.developer_id === auth.user?.id))

const loadList = async () => {
  const result = await extensionApi.list({ keyword: keyword.value || undefined, page: 1, page_size: 100 })
  rows.value = result.items || []
}
const loadCategories = async () => (categories.value = await categoryApi.list())
const openCreate = () => {
  editing.value = null
  Object.assign(form, { name: '', slug: '', summary: '', description: '', category_id: '', current_version: '1.0.0' })
  formVisible.value = true
}
const openEdit = (row) => {
  editing.value = row
  Object.assign(form, row)
  formVisible.value = true
}
const saveModule = async () => {
  await formRef.value.validate()
  saving.value = true
  try {
    if (editing.value?.id) {
      await extensionApi.update(editing.value.id, form)
      ElMessage.success({ message: '模块已更新', grouping: true })
    } else {
      await extensionApi.create(form)
      ElMessage.success({ message: '模块已创建', grouping: true })
    }
    formVisible.value = false
    await loadList()
  } finally {
    saving.value = false
  }
}
const submit = async (row) => {
  await extensionApi.submit(row.id)
  ElMessage.success({ message: '已提交审核', grouping: true })
  loadList()
}
const openVersion = (row) => {
  editing.value = row
  Object.assign(versionForm, { version: '', release_notes: '', compatibility: '' })
  versionVisible.value = true
}
const publishVersion = async () => {
  await versionFormRef.value.validate()
  saving.value = true
  try {
    await extensionApi.publishVersion(editing.value.id, versionForm)
    ElMessage.success({ message: '新版本已发布', grouping: true })
    versionVisible.value = false
    await loadList()
  } finally {
    saving.value = false
  }
}
const openCompatibility = (row) => {
  editing.value = row
  Object.assign(compatForm, { platform: '', version_range: '', note: '' })
  compatVisible.value = true
}
const saveCompatibility = async () => {
  await compatFormRef.value.validate()
  saving.value = true
  try {
    await extensionApi.addCompatibility(editing.value.id, compatForm)
    ElMessage.success({ message: '兼容性说明已保存', grouping: true })
    compatVisible.value = false
  } finally {
    saving.value = false
  }
}
onMounted(async () => Promise.all([loadCategories(), loadList()]))
</script>

<style scoped>
.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0 14px;
}

@media (max-width: 720px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
