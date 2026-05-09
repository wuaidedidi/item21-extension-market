<template>
  <main class="login-page">
    <section class="login-shell">
      <div class="brand-pane">
        <div class="brand-mark">EC</div>
        <div class="brand-copy">
          <p class="eyebrow">企业内部模块市场</p>
          <h1>让插件从发布、审核到安装升级形成闭环</h1>
          <p class="intro">集中管理内部工具、主题插件和功能扩展包，沉淀安装记录、版本更新、评分评论和使用统计。</p>
        </div>
        <div class="preview-panel">
          <div class="preview-header">
            <span>模块运营概览</span>
            <el-tag type="success">实时联动</el-tag>
          </div>
          <div class="preview-grid">
            <div><strong>42</strong><span>企业扩展</span></div>
            <div><strong>18</strong><span>今日启用</span></div>
            <div><strong>4.8</strong><span>平均评分</span></div>
          </div>
          <div class="bars">
            <i style="height: 46%"></i>
            <i style="height: 62%"></i>
            <i style="height: 82%"></i>
            <i style="height: 54%"></i>
            <i style="height: 74%"></i>
          </div>
        </div>
      </div>
      <div class="form-pane">
        <div class="form-inner">
          <h2>{{ mode === 'login' ? '登录工作台' : '注册普通账号' }}</h2>
          <p>{{ mode === 'login' ? '进入模块市场，管理扩展、审核和安装记录。' : '新账号默认拥有普通使用者角色。' }}</p>
          <el-tabs v-model="mode" stretch>
            <el-tab-pane label="登录" name="login">
              <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules" label-position="top" @keyup.enter="handleLogin">
                <el-form-item label="用户名" prop="username">
                  <el-input v-model.trim="loginForm.username" autocomplete="username" placeholder="请输入用户名" />
                </el-form-item>
                <el-form-item label="密码" prop="password">
                  <el-input v-model="loginForm.password" autocomplete="current-password" type="password" show-password placeholder="请输入密码" />
                </el-form-item>
                <el-button type="primary" size="large" class="submit-btn" :loading="loading" @click="handleLogin">登录</el-button>
              </el-form>
            </el-tab-pane>
            <el-tab-pane label="注册" name="register">
              <el-form ref="registerFormRef" :model="registerForm" :rules="registerRules" label-position="top">
                <el-form-item label="用户名" prop="username">
                  <el-input v-model.trim="registerForm.username" autocomplete="username" placeholder="3-50 位字符" />
                </el-form-item>
                <el-form-item label="昵称" prop="display_name">
                  <el-input v-model.trim="registerForm.display_name" placeholder="请输入昵称" />
                </el-form-item>
                <el-form-item label="邮箱" prop="email">
                  <el-input v-model.trim="registerForm.email" autocomplete="email" placeholder="可选" />
                </el-form-item>
                <el-form-item label="密码" prop="password">
                  <el-input v-model="registerForm.password" autocomplete="new-password" type="password" show-password placeholder="至少 6 位" />
                </el-form-item>
                <el-button type="primary" size="large" class="submit-btn" :loading="loading" @click="handleRegister">创建账号</el-button>
              </el-form>
            </el-tab-pane>
          </el-tabs>
        </div>
      </div>
    </section>
  </main>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { z } from 'zod'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const mode = ref('login')
const loading = ref(false)
const loginFormRef = ref()
const registerFormRef = ref()

const loginForm = reactive({ username: '', password: '' })
const registerForm = reactive({ username: '', display_name: '', email: '', password: '' })

const required = (message) => ({ required: true, message, trigger: 'blur' })
const emailValidator = (_rule, value, callback) => {
  if (!value) return callback()
  const result = z.string().email().safeParse(value)
  callback(result.success ? undefined : new Error('邮箱格式不正确'))
}
const loginRules = {
  username: [required('请输入用户名')],
  password: [required('请输入密码')]
}
const registerRules = {
  username: [required('请输入用户名'), { min: 3, message: '用户名至少 3 位', trigger: 'blur' }],
  display_name: [required('请输入昵称')],
  email: [{ validator: emailValidator, trigger: 'blur' }],
  password: [required('请输入密码'), { min: 6, message: '密码至少 6 位', trigger: 'blur' }]
}

const handleLogin = async () => {
  await loginFormRef.value.validate()
  loading.value = true
  try {
    await auth.login(loginForm)
    ElMessage.success({ message: '登录成功', grouping: true })
    router.replace(route.query.redirect || '/dashboard')
  } finally {
    loading.value = false
  }
}

const handleRegister = async () => {
  await registerFormRef.value.validate()
  loading.value = true
  try {
    await auth.register({
      ...registerForm,
      email: registerForm.email || null,
      phone: null
    })
    ElMessage.success({ message: '注册成功，请登录', grouping: true })
    mode.value = 'login'
    loginForm.username = registerForm.username
    loginForm.password = ''
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  --page-padding: 36px;
  min-height: 100dvh;
  display: grid;
  place-items: center;
  padding: var(--page-padding);
}

.login-shell {
  width: min(clamp(1060px, 78vw, 1280px), calc(100vw - var(--page-padding) * 2));
  min-height: min(clamp(600px, 68dvh, 740px), calc(100dvh - var(--page-padding) * 2));
  display: grid;
  grid-template-columns: minmax(560px, 1.08fr) minmax(420px, 0.92fr);
  overflow: hidden;
  background: rgba(255, 255, 255, 0.96);
  border: 1px solid rgba(219, 232, 235, 0.95);
  border-radius: 8px;
  box-shadow: 0 28px 80px rgba(12, 37, 48, 0.18);
}

.brand-pane {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 48px;
  background:
    linear-gradient(140deg, rgba(12, 37, 48, 0.92), rgba(12, 87, 98, 0.86)),
    linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.08));
  color: #fff;
}

.brand-pane::after {
  content: "";
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.06) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.06) 1px, transparent 1px);
  background-size: 34px 34px;
  opacity: 0.5;
  pointer-events: none;
}

.brand-mark,
.brand-copy,
.preview-panel {
  position: relative;
  z-index: 1;
}

.brand-mark {
  width: 54px;
  height: 54px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.16);
  border: 1px solid rgba(255, 255, 255, 0.26);
  font-weight: 800;
}

.eyebrow {
  margin: 0 0 16px;
  color: #b7edf0;
  font-weight: 700;
}

h1 {
  max-width: 620px;
  margin: 0;
  font-size: clamp(36px, 4vw, 54px);
  line-height: 1.12;
  letter-spacing: 0;
}

.intro {
  max-width: 600px;
  margin: 20px 0 0;
  color: rgba(255, 255, 255, 0.82);
  font-size: 16px;
  line-height: 1.85;
}

.preview-panel {
  padding: 20px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.13);
  border: 1px solid rgba(255, 255, 255, 0.18);
}

.preview-header,
.preview-grid {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}

.preview-grid {
  margin-top: 18px;
}

.preview-grid div {
  flex: 1;
  min-width: 0;
}

.preview-grid strong,
.preview-grid span {
  display: block;
}

.preview-grid strong {
  font-size: 26px;
}

.preview-grid span {
  margin-top: 6px;
  color: rgba(255, 255, 255, 0.75);
}

.bars {
  display: flex;
  align-items: end;
  gap: 10px;
  height: 94px;
  margin-top: 18px;
}

.bars i {
  flex: 1;
  border-radius: 6px 6px 0 0;
  background: linear-gradient(180deg, #f4d17c, #50c0b6);
}

.form-pane {
  display: grid;
  place-items: center;
  padding: 48px 42px;
}

.form-inner {
  width: 100%;
  max-width: 460px;
}

.form-inner h2 {
  margin: 0 0 10px;
  font-size: 28px;
}

.form-inner p {
  margin: 0 0 24px;
  color: var(--muted);
  line-height: 1.7;
}

.submit-btn {
  width: 100%;
  margin-top: 8px;
}

@media (max-width: 1200px) {
  .login-shell {
    grid-template-columns: minmax(500px, 1fr) minmax(390px, 0.9fr);
  }
  .brand-pane {
    padding: 38px;
  }
}

@media (max-width: 960px) {
  .login-page {
    --page-padding: 20px;
  }
  .login-shell {
    width: 100%;
    grid-template-columns: 1fr;
  }
  .brand-pane {
    min-height: 320px;
  }
}

@media (max-width: 640px) {
  .login-page {
    --page-padding: 0px;
  }
  .login-shell {
    border-radius: 0;
    min-height: 100dvh;
  }
  .brand-pane {
    padding: 28px;
    min-height: 260px;
  }
  .preview-panel {
    display: none;
  }
  .form-pane {
    padding: 28px;
  }
}
</style>
