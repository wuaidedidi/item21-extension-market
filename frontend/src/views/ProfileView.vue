<template>
  <section class="profile-page">
    <div class="main-card profile-card">
      <div class="profile-head">
        <div class="avatar">{{ initials }}</div>
        <div>
          <h2>{{ auth.user?.display_name }}</h2>
          <p>{{ roleMap[auth.role] }} · {{ auth.user?.username }}</p>
        </div>
      </div>
      <el-form ref="profileFormRef" :model="profileForm" :rules="profileRules" label-position="top" class="profile-form">
        <el-form-item label="昵称" prop="display_name" required>
          <el-input v-model.trim="profileForm.display_name" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model.trim="profileForm.email" placeholder="可选" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model.trim="profileForm.phone" placeholder="可选" />
        </el-form-item>
        <el-form-item label="个人说明" prop="bio" class="wide">
          <el-input v-model="profileForm.bio" type="textarea" :rows="4" placeholder="可选" />
        </el-form-item>
      </el-form>
      <el-button type="primary" :loading="saving" @click="saveProfile">保存资料</el-button>
    </div>

    <div class="main-card password-card">
      <h2>修改密码</h2>
      <el-form ref="passwordFormRef" :model="passwordForm" :rules="passwordRules" label-position="top" class="password-form">
        <el-form-item label="原密码" prop="old_password" required>
          <el-input v-model="passwordForm.old_password" type="password" show-password autocomplete="current-password" />
        </el-form-item>
        <el-form-item label="新密码" prop="new_password" required>
          <el-input v-model="passwordForm.new_password" type="password" show-password autocomplete="new-password" />
        </el-form-item>
      </el-form>
      <el-button type="primary" :loading="savingPassword" @click="changePassword">更新密码</el-button>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { z } from 'zod'
import { useAuthStore } from '../stores/auth'
import { roleMap } from '../utils/format'

const auth = useAuthStore()
const profileFormRef = ref()
const passwordFormRef = ref()
const saving = ref(false)
const savingPassword = ref(false)
const profileForm = reactive({ display_name: '', email: '', phone: '', bio: '' })
const passwordForm = reactive({ old_password: '', new_password: '' })

const initials = computed(() => (auth.user?.display_name || '用').slice(0, 1))
const emailValidator = (_rule, value, callback) => {
  if (!value) return callback()
  callback(z.string().email().safeParse(value).success ? undefined : new Error('邮箱格式不正确'))
}
const phoneValidator = (_rule, value, callback) => {
  if (!value) return callback()
  callback(/^1[3-9]\d{9}$/.test(value) ? undefined : new Error('手机号格式不正确'))
}
const profileRules = {
  display_name: [{ required: true, message: '请输入昵称', trigger: 'blur' }],
  email: [{ validator: emailValidator, trigger: 'blur' }],
  phone: [{ validator: phoneValidator, trigger: 'blur' }]
}
const passwordRules = {
  old_password: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '新密码至少 6 位', trigger: 'blur' }
  ]
}

const fill = () => {
  Object.assign(profileForm, {
    display_name: auth.user?.display_name || '',
    email: auth.user?.email || '',
    phone: auth.user?.phone || '',
    bio: auth.user?.bio || ''
  })
}
const saveProfile = async () => {
  await profileFormRef.value.validate()
  saving.value = true
  try {
    await auth.updateProfile({ ...profileForm, email: profileForm.email || null, phone: profileForm.phone || null, bio: profileForm.bio || null })
    ElMessage.success({ message: '个人资料已更新', grouping: true })
  } finally {
    saving.value = false
  }
}
const changePassword = async () => {
  await passwordFormRef.value.validate()
  savingPassword.value = true
  try {
    await auth.changePassword(passwordForm)
    Object.assign(passwordForm, { old_password: '', new_password: '' })
    ElMessage.success({ message: '密码已更新', grouping: true })
  } finally {
    savingPassword.value = false
  }
}
onMounted(fill)
</script>

<style scoped>
.profile-page {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 420px;
  gap: 20px;
}

.profile-head {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 22px;
}

.avatar {
  width: 62px;
  height: 62px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: var(--brand);
  color: #fff;
  font-size: 24px;
  font-weight: 800;
}

h2,
p {
  margin: 0;
}

p {
  margin-top: 6px;
  color: var(--muted);
}

.profile-form {
  max-width: 880px;
  display: grid;
  grid-template-columns: repeat(2, minmax(260px, 1fr));
  gap: 0 18px;
}

.profile-form .wide {
  grid-column: 1 / -1;
  max-width: 620px;
}

.password-form {
  max-width: 420px;
}

.password-card h2 {
  margin-bottom: 18px;
}

@media (max-width: 980px) {
  .profile-page,
  .profile-form {
    grid-template-columns: 1fr;
  }
  .profile-form .wide {
    max-width: none;
  }
}
</style>
