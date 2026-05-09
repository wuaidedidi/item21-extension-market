<template>
  <section class="main-card">
    <div class="toolbar">
      <div class="toolbar-left"><strong>安装记录管理</strong></div>
      <div class="toolbar-right"><el-button :icon="Refresh" @click="loadList">刷新</el-button></div>
    </div>
    <el-table :data="rows" border>
      <el-table-column prop="extension_name" label="模块" min-width="160" show-overflow-tooltip />
      <el-table-column prop="installed_version" label="安装版本" width="120" />
      <el-table-column prop="pending_upgrade_version" label="待升级版本" width="130">
        <template #default="{ row }">{{ row.pending_upgrade_version || '-' }}</template>
      </el-table-column>
      <el-table-column prop="environment" label="环境" width="130" />
      <el-table-column label="启用状态" width="110">
        <template #default="{ row }"><el-tag :type="row.enabled ? 'success' : 'info'">{{ row.enabled ? '已启用' : '已停用' }}</el-tag></template>
      </el-table-column>
      <el-table-column label="安装时间" min-width="170">
        <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="230" fixed="right">
        <template #default="{ row }">
          <el-button :icon="SwitchButton" @click="toggle(row)">{{ row.enabled ? '停用' : '启用' }}</el-button>
          <el-button :icon="Refresh" type="primary" :disabled="!row.pending_upgrade_version" @click="upgrade(row)">升级</el-button>
        </template>
      </el-table-column>
    </el-table>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh, SwitchButton } from '@element-plus/icons-vue'
import { extensionApi } from '../api/market'
import { formatDate } from '../utils/format'

const rows = ref([])
const loadList = async () => (rows.value = await extensionApi.records())
const toggle = async (row) => {
  await extensionApi.toggleRecord(row.id)
  ElMessage.success({ message: '状态已更新', grouping: true })
  loadList()
}
const upgrade = async (row) => {
  await extensionApi.upgradeRecord(row.id)
  ElMessage.success({ message: '升级成功', grouping: true })
  loadList()
}
onMounted(loadList)
</script>
