import { createRouter, createWebHistory } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'

const LoginView = () => import('../views/LoginView.vue')
const MainLayout = () => import('../views/MainLayout.vue')
const DashboardView = () => import('../views/DashboardView.vue')
const MarketView = () => import('../views/MarketView.vue')
const PublishView = () => import('../views/PublishView.vue')
const ReviewView = () => import('../views/ReviewView.vue')
const CategoryView = () => import('../views/CategoryView.vue')
const InstallRecordsView = () => import('../views/InstallRecordsView.vue')
const VersionView = () => import('../views/VersionView.vue')
const AnalyticsView = () => import('../views/AnalyticsView.vue')
const ProfileView = () => import('../views/ProfileView.vue')

const routes = [
  { path: '/login', name: 'login', component: LoginView },
  {
    path: '/',
    component: MainLayout,
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', name: 'dashboard', component: DashboardView, meta: { title: '工作台' } },
      { path: 'market', name: 'market', component: MarketView, meta: { title: '模块市场' } },
      { path: 'publish', name: 'publish', component: PublishView, meta: { title: '发布管理', roles: ['admin', 'developer'] } },
      { path: 'review', name: 'review', component: ReviewView, meta: { title: '审核中心', roles: ['admin', 'reviewer'] } },
      { path: 'categories', name: 'categories', component: CategoryView, meta: { title: '分类管理', roles: ['admin'] } },
      { path: 'records', name: 'records', component: InstallRecordsView, meta: { title: '安装记录' } },
      { path: 'versions', name: 'versions', component: VersionView, meta: { title: '版本更新', roles: ['admin', 'developer', 'user', 'reviewer'] } },
      { path: 'analytics', name: 'analytics', component: AnalyticsView, meta: { title: '使用统计', roles: ['admin', 'developer', 'reviewer'] } },
      { path: 'profile', name: 'profile', component: ProfileView, meta: { title: '个人中心' } }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (to.name === 'login') {
    return true
  }
  if (!auth.token) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (!auth.user) {
    try {
      await auth.fetchMe()
    } catch {
      auth.logout()
      return { name: 'login' }
    }
  }
  const roles = to.meta.roles
  if (roles && !roles.includes(auth.role)) {
    ElMessage.warning({ message: '暂无权限访问该页面', grouping: true })
    return { name: 'dashboard' }
  }
  return true
})

export default router
