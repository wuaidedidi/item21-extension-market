<template>
  <section class="analytics">
    <div class="responsive-grid">
      <StatCard label="今日安装数" :value="metrics.today_installs" icon="Download" tone="teal" />
      <StatCard label="模块总数" :value="metrics.extension_total" icon="Box" tone="ink" />
      <StatCard label="活跃用户数" :value="metrics.active_user_count" icon="UserFilled" tone="green" />
      <StatCard label="待升级记录" :value="metrics.pending_upgrade_count" icon="Refresh" tone="amber" />
    </div>
    <div class="main-card">
      <div class="toolbar">
        <div><h2>近 7 日使用统计</h2><p class="muted">统计数据由安装、升级和评论动作写入 SQLite。</p></div>
        <el-button :icon="Refresh" @click="loadAll">刷新</el-button>
      </div>
      <div class="bars-chart">
        <div v-for="row in series" :key="row.date" class="day">
          <div class="column">
            <i class="install" :style="{ height: barHeight(row.install_count) }"></i>
            <i class="upgrade" :style="{ height: barHeight(row.upgrade_count) }"></i>
          </div>
          <strong>{{ shortDate(row.date) }}</strong>
          <span>安装 {{ row.install_count }} / 升级 {{ row.upgrade_count }}</span>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import StatCard from '../components/StatCard.vue'
import { dashboardApi } from '../api/market'
import { shortDate } from '../utils/format'

const metrics = reactive({ today_installs: 0, extension_total: 0, active_user_count: 0, pending_upgrade_count: 0 })
const series = ref([])
const loadAll = async () => {
  const [m, s] = await Promise.all([dashboardApi.metrics(), dashboardApi.series()])
  Object.assign(metrics, m)
  series.value = s
}
const barHeight = (value) => {
  const max = Math.max(1, ...series.value.flatMap((item) => [item.install_count, item.upgrade_count]))
  return `${Math.max(8, (value / max) * 100)}%`
}
onMounted(loadAll)
</script>

<style scoped>
.analytics {
  display: grid;
  gap: 20px;
}

h2 {
  margin: 0;
  font-size: 18px;
}

.bars-chart {
  display: grid;
  grid-template-columns: repeat(7, minmax(110px, 1fr));
  gap: 16px;
  overflow-x: auto;
}

.day {
  min-width: 110px;
  display: grid;
  gap: 8px;
  text-align: center;
}

.column {
  height: 220px;
  display: flex;
  align-items: end;
  justify-content: center;
  gap: 8px;
  padding: 12px;
  background: #f6fafb;
  border: 1px solid var(--line);
  border-radius: 8px;
}

.column i {
  width: 28px;
  min-height: 8px;
  border-radius: 6px 6px 0 0;
}

.install {
  background: linear-gradient(180deg, var(--brand), #55b3a7);
}

.upgrade {
  background: linear-gradient(180deg, #e6a23c, #f0c36a);
}

.day span {
  color: var(--muted);
  font-size: 12px;
}
</style>
