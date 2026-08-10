const SESSION_KEY = 'greenchainSession'

function getSession() {
  return wx.getStorageSync(SESSION_KEY) || {}
}

function saveSession(session) {
  const normalized = {
    token: session.token || '',
    role: session.role || '',
    userId: session.userId || '',
    realName: session.realName || ''
  }
  wx.setStorageSync(SESSION_KEY, normalized)
  // 兼容旧版本已保存的 token。
  wx.setStorageSync('token', normalized.token)
  return normalized
}

function clearSession() {
  wx.removeStorageSync(SESSION_KEY)
  wx.removeStorageSync('token')
}

function getToken() {
  return getSession().token || wx.getStorageSync('token') || ''
}

function routeByRole(role) {
  if (role === 'BANK') return '/pages/bank/dashboard'
  if (role === 'ALLIANCE') return '/pages/alliance/members'
  return '/pages/home/home'
}

module.exports = {
  clearSession,
  getSession,
  getToken,
  routeByRole,
  saveSession
}
