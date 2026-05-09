<template>
  <section class="dashboard">
    <div class="responsive-grid">
      <StatCard label="今日安装数" :value="metrics.today_installs" icon="Download" tone="teal" hint="安装记录实时写入数据库" />
      <StatCard label="模块总数" :value="metrics.extension_total" icon="Box" tone="ink" hint="覆盖草稿、审核和上架模块" />
      <StatCard label="待审核数" :value="metrics.pending_review_count" icon="DocumentChecked" tone="amber" hint="审核员可在审核中心处理" />
      <StatCard label="平均评分" :value="Number(metrics.avg_rating || 0).toFixed(1)" icon="Star" tone="green" hint="来自真实评论数据" />
    </div>

    <div class="two-col dashboard-main">
      <div class="main-card">
        <div class="toolbar">
          <div>
            <h2>模块市场动态</h2>
            <p class="muted">按发布时间展示最新模块，支持快速进入详情和安装。</p>
          </div>
          <el-button :icon="Refresh" @click="loadAll">刷新</el-button>
        </div>
        <div class="card-grid">
          <ExtensionCard v-for="item in extensions" :key="item.id" :item="item" @detail="openDetail" @install="installModule" />
        </div>
      </div>
      <div class="main-card">
        <div class="toolbar">
          <div>
            <h2>使用趋势</h2>
            <p class="muted">安装、升级和活跃数据来自 usage_stats。</p>
          </div>
        </div>
        <div class="chart">
          <div v-for="row in series" :key="row.date" class="chart-row">
            <span>{{ shortDate(row.date) }}</span>
            <div class="bar-track"><i :style="{ width: barWidth(row.install_count) }"></i></div>
            <strong>{{ row.install_count }}</strong>
          </div>
        </div>
        <div class="upgrade-box">
          <span>待升级记录</span>
          <strong>{{ metrics.pending_upgrade_count }}</strong>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import StatCard from '../components/StatCard.vue'
import ExtensionCard from '../components/ExtensionCard.vue'
import { dashboardApi, extensionApi } from '../api/market'
import { shortDate } from '../utils/format'

const metrics = reactive({
  today_installs: 0,
  extension_total: 0,
  pending_review_count: 0,
  avg_rating: 0,
  active_user_count: 0,
  pending_upgrade_count: 0
})
const series = ref([])
const extensions = ref([])

const loadAll = async () => {
  const [m, s, list] = await Promise.all([
    dashboardApi.metrics(),
    dashboardApi.series(),
    extensionApi.list({ page: 1, page_size: 4 })
  ])
  Object.assign(metrics, m)
  series.value = s
  extensions.value = list.items || []
}

const barWidth = (value) => {
  const max = Math.max(1, ...series.value.map((row) => row.install_count))
  return `${Math.max(8, (value / max) * 100)}%`
}

const openDetail = (item) => {
  ElMessage.info({ message: `可在模块市场查看「${item.name}」完整详情`, grouping: true })
}

const installModule = async (item) => {
  await extensionApi.install(item.id, { environment: '企业内网' })
  ElMessage.success({ message: '安装成功', grouping: true })
  await loadAll()
}

onMounted(loadAll)
</script>

<style scoped>
.dashboard {
  display: grid;
  gap: 20px;
}

.dashboard-main {
  align-items: stretch;
}

h2 {
  margin: 0;
  font-size: 18px;
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.chart {
  display: grid;
  gap: 14px;
}

.chart-row {
  display: grid;
  grid-template-columns: 56px minmax(0, 1fr) 40px;
  gap: 10px;
  align-items: center;
}

.bar-track {
  height: 12px;
  background: #e8f0f1;
  border-radius: 8px;
  overflow: hidden;
}

.bar-track i {
  display: block;
  height: 100%;
  background: linear-gradient(90deg, var(--brand), #43aa99);
}

.upgrade-box {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 22px;
  padding: 18px;
  border-radius: 8px;
  background: #f7fbf7;
  border: 1px solid #dcebdd;
}

.upgrade-box strong {
  font-size: 30px;
  color: var(--brand-dark);
}

@media (max-width: 720px) {
  .card-grid {
    grid-template-columns: 1fr;
  }
}
</style>
