<template>
  <section class="main-card">
    <div class="toolbar">
      <div class="toolbar-left"><strong>插件分类管理</strong></div>
      <div class="toolbar-right"><el-button :icon="Plus" type="primary" @click="openForm()">新增分类</el-button></div>
    </div>
    <el-table :data="rows" border>
      <el-table-column prop="name" label="分类名称" width="160" />
      <el-table-column prop="description" label="说明" min-width="240" show-overflow-tooltip />
      <el-table-column prop="sort_order" label="排序" width="100" />
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button :icon="Edit" @click="openForm(row)">编辑</el-button>
          <el-popconfirm title="确认删除该分类？" confirm-button-text="删除" cancel-button-text="取消" @confirm="remove(row)">
            <template #reference><el-button :icon="Delete" type="danger">删除</el-button></template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>
    <el-dialog v-model="visible" :title="form.id ? '编辑分类' : '新增分类'" width="520px">
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
        <el-form-item label="分类名称" prop="name" required><el-input v-model.trim="form.name" /></el-form-item>
        <el-form-item label="排序" prop="sort_order"><el-input-number v-model="form.sort_order" :min="0" :max="999" /></el-form-item>
        <el-form-item label="说明" prop="description"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="visible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Delete, Edit, Plus } from '@element-plus/icons-vue'
import { categoryApi } from '../api/market'

const rows = ref([])
const visible = ref(false)
const saving = ref(false)
const formRef = ref()
const form = reactive({ id: null, name: '', description: '', sort_order: 0 })
const rules = { name: [{ required: true, message: '请输入分类名称', trigger: 'blur' }] }

const loadList = async () => (rows.value = await categoryApi.list())
const openForm = (row) => {
  Object.assign(form, row || { id: null, name: '', description: '', sort_order: 0 })
  visible.value = true
}
const save = async () => {
  await formRef.value.validate()
  saving.value = true
  try {
    if (form.id) await categoryApi.update(form.id, form)
    else await categoryApi.create(form)
    ElMessage.success({ message: '保存成功', grouping: true })
    visible.value = false
    await loadList()
  } finally {
    saving.value = false
  }
}
const remove = async (row) => {
  await categoryApi.remove(row.id)
  ElMessage.success({ message: '删除成功', grouping: true })
  loadList()
}
onMounted(loadList)
</script>
