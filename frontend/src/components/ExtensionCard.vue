<template>
  <article class="extension-card">
    <div class="card-head">
      <div>
        <h3>{{ item.name }}</h3>
        <p>{{ item.category_name || '未分类' }} · {{ item.current_version }}</p>
      </div>
      <el-tag class="status-tag" :type="status.type">{{ status.text }}</el-tag>
    </div>
    <p class="summary">{{ item.summary }}</p>
    <div class="metrics">
      <span><el-icon><Download /></el-icon>{{ item.install_count }} 安装</span>
      <span><el-icon><Star /></el-icon>{{ Number(item.avg_rating || 0).toFixed(1) }}</span>
      <span><el-icon><User /></el-icon>{{ item.developer_name }}</span>
    </div>
    <div class="actions">
      <el-button :icon="View" @click="$emit('detail', item)">详情</el-button>
      <el-button v-if="item.status === 'approved'" type="primary" :icon="CircleCheck" @click="$emit('install', item)">安装启用</el-button>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'
import { CircleCheck, Download, Star, User, View } from '@element-plus/icons-vue'

const props = defineProps({ item: { type: Object, required: true } })
defineEmits(['detail', 'install'])

const statusMap = {
  approved: { text: '已上架', type: 'success' },
  pending: { text: '待审核', type: 'warning' },
  rejected: { text: '已驳回', type: 'danger' },
  draft: { text: '草稿', type: 'info' }
}
const status = computed(() => statusMap[props.item.status] || statusMap.draft)
</script>

<style scoped>
.extension-card {
  display: flex;
  flex-direction: column;
  min-height: 238px;
  padding: 18px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 8px;
  box-shadow: 0 10px 26px rgba(22, 48, 56, 0.08);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.extension-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 18px 36px rgba(22, 48, 56, 0.12);
}

.card-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

h3 {
  margin: 0 0 6px;
  font-size: 18px;
}

.card-head p,
.summary {
  margin: 0;
  color: var(--muted);
  line-height: 1.7;
}

.summary {
  margin-top: 14px;
  min-height: 50px;
}

.metrics {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: auto;
  padding-top: 14px;
  color: #42535d;
  font-size: 13px;
}

.metrics span {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  padding-top: 16px;
}
</style>
