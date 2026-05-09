<template>
  <section class="main-card">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-select v-model="selectedId" filterable placeholder="选择模块" style="width: 280px" @change="loadVersions">
          <el-option v-for="item in modules" :key="item.id" :label="`${item.name} ${item.current_version}`" :value="item.id" />
        </el-select>
      </div>
      <div class="toolbar-right"><el-button :icon="Refresh" @click="loadAll">刷新</el-button></div>
    </div>
    <div class="two-col">
      <el-table :data="versions" border>
        <el-table-column prop="version" label="版本" width="120" />
        <el-table-column prop="release_notes" label="发布说明" min-width="260" show-overflow-tooltip />
        <el-table-column prop="compatibility" label="兼容性" min-width="220" show-overflow-tooltip />
        <el-table-column label="最新" width="90"><template #default="{ row }"><el-tag v-if="row.is_latest" type="success">是</el-tag><span v-else>-</span></template></el-table-column>
      </el-table>
      <div class="version-side">
        <h3>升级提醒</h3>
        <div v-for="record in pendingRecords" :key="record.id" class="record-item">
          <strong>{{ record.extension_name }}</strong>
          <span>{{ record.installed_version }} → {{ record.pending_upgrade_version }}</span>
          <el-button size="small" type="primary" @click="upgrade(record)">升级</el-button>
        </div>
        <el-empty v-if="!pendingRecords.length" description="暂无待升级记录" :image-size="90" />
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { extensionApi } from '../api/market'

const modules = ref([])
const versions = ref([])
const records = ref([])
const selectedId = ref(null)
const pendingRecords = computed(() => records.value.filter((item) => item.pending_upgrade_version))

const loadModules = async () => {
  const result = await extensionApi.list({ page: 1, page_size: 100 })
  modules.value = result.items || []
  selectedId.value = selectedId.value || modules.value[0]?.id
}
const loadVersions = async () => {
  versions.value = selectedId.value ? await extensionApi.versions(selectedId.value) : []
}
const loadRecords = async () => (records.value = await extensionApi.records())
const loadAll = async () => {
  await loadModules()
  await Promise.all([loadVersions(), loadRecords()])
}
const upgrade = async (record) => {
  await extensionApi.upgradeRecord(record.id)
  ElMessage.success({ message: '升级成功', grouping: true })
  await loadAll()
}
onMounted(loadAll)
</script>

<style scoped>
.version-side {
  min-height: 320px;
  padding: 18px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #f8fbfb;
}

.version-side h3 {
  margin: 0 0 14px;
}

.record-item {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 8px 12px;
  align-items: center;
  padding: 12px;
  margin-bottom: 10px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 8px;
}

.record-item span {
  color: var(--muted);
  font-size: 13px;
}

.record-item .el-button {
  grid-row: span 2;
}
</style>
