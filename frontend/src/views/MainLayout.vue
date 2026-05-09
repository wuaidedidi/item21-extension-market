<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="side-brand">
        <span>EC</span>
        <strong>扩展中心</strong>
      </div>
      <nav>
        <RouterLink v-for="item in visibleMenus" :key="item.path" :to="item.path" class="nav-item">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </RouterLink>
      </nav>
    </aside>
    <div class="content-wrap">
      <header class="topbar">
        <div>
          <h1>{{ pageTitle }}</h1>
          <p>{{ titleMap[route.name] || '管理模块发布、审核、安装、版本和统计。' }}</p>
        </div>
        <div class="user-panel">
          <el-tag effect="plain">{{ roleLabel }}</el-tag>
          <el-dropdown trigger="click">
            <button class="avatar-btn" type="button">
              <el-icon><User /></el-icon>
              <span>{{ auth.user?.display_name }}</span>
            </button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="router.push('/profile')">个人中心</el-dropdown-item>
                <el-dropdown-item divided @click="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>
      <main class="main-area">
        <RouterView />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Box,
  DataAnalysis,
  DocumentChecked,
  Download,
  Grid,
  House,
  Management,
  Refresh,
  User
} from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const menus = [
  { label: '工作台', path: '/dashboard', icon: House },
  { label: '模块市场', path: '/market', icon: Box },
  { label: '发布管理', path: '/publish', icon: Management, roles: ['admin', 'developer'] },
  { label: '审核中心', path: '/review', icon: DocumentChecked, roles: ['admin', 'reviewer'] },
  { label: '分类管理', path: '/categories', icon: Grid, roles: ['admin'] },
  { label: '安装记录', path: '/records', icon: Download },
  { label: '版本更新', path: '/versions', icon: Refresh },
  { label: '使用统计', path: '/analytics', icon: DataAnalysis, roles: ['admin', 'developer', 'reviewer'] }
]

const titleMap = {
  dashboard: '根据角色展示待办、安装动态和模块运营指标。',
  market: '查看已上架模块，完成安装启用、评分和兼容性查看。',
  publish: '开发者发布模块、提交审核并管理版本更新。',
  review: '审核员处理待审核模块并保留流转日志。',
  categories: '维护模块分类，保证市场检索和归档清晰。',
  records: '查看安装版本、启用状态和待升级提醒。',
  versions: '追踪模块版本发布、通知和升级历史。',
  analytics: '观察安装、升级、评分与活跃趋势。',
  profile: '维护个人资料和账号密码。'
}

const roleNames = { admin: '系统管理员', developer: '插件开发者', reviewer: '审核员', user: '普通使用者' }
const visibleMenus = computed(() => menus.filter((item) => !item.roles || item.roles.includes(auth.role)))
const roleLabel = computed(() => roleNames[auth.role] || '访客')
const pageTitle = computed(() => route.meta.title || '扩展中心')

const logout = () => {
  auth.logout()
  router.replace('/login')
}
</script>

<style scoped>
.app-shell {
  min-height: 100dvh;
  display: grid;
  grid-template-columns: 252px minmax(0, 1fr);
}

.sidebar {
  position: sticky;
  top: 0;
  height: 100dvh;
  padding: 22px 16px;
  background: linear-gradient(180deg, #0c2530, #123743);
  color: #fff;
}

.side-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 10px 24px;
}

.side-brand span {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.14);
  font-weight: 800;
}

.side-brand strong {
  font-size: 18px;
}

nav {
  display: grid;
  gap: 8px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 44px;
  padding: 0 14px;
  border-radius: 8px;
  color: rgba(255, 255, 255, 0.75);
  transition: 0.2s ease;
}

.nav-item.router-link-active,
.nav-item:hover {
  background: rgba(255, 255, 255, 0.13);
  color: #fff;
}

.content-wrap {
  min-width: 0;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  padding: 18px 28px;
  background: rgba(246, 250, 251, 0.9);
  backdrop-filter: blur(16px);
  border-bottom: 1px solid rgba(210, 224, 227, 0.88);
}

.topbar h1 {
  margin: 0;
  font-size: 22px;
}

.topbar p {
  margin: 6px 0 0;
  color: var(--muted);
  font-size: 13px;
}

.user-panel {
  display: flex;
  align-items: center;
  gap: 12px;
}

.avatar-btn {
  height: 40px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 12px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #fff;
  cursor: pointer;
  color: var(--text);
}

.main-area {
  width: 100%;
  padding: 24px 28px 42px;
}

@media (max-width: 960px) {
  .app-shell {
    grid-template-columns: 1fr;
  }
  .sidebar {
    position: static;
    height: auto;
  }
  nav {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .topbar {
    align-items: flex-start;
    flex-direction: column;
    padding: 16px;
  }
  .main-area {
    padding: 16px;
  }
}
</style>
