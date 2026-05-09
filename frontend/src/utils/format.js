export const statusMap = {
  approved: { text: '已上架', type: 'success' },
  pending: { text: '待审核', type: 'warning' },
  rejected: { text: '已驳回', type: 'danger' },
  draft: { text: '草稿', type: 'info' }
}

export const roleMap = {
  admin: '系统管理员',
  developer: '插件开发者',
  reviewer: '审核员',
  user: '普通使用者'
}

export const formatDate = (value) => {
  if (!value) return '-'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '-'
  return date.toLocaleString('zh-CN', { hour12: false })
}

export const shortDate = (value) => {
  if (!value) return ''
  const date = new Date(value)
  return `${date.getMonth() + 1}/${date.getDate()}`
}
