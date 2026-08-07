const authService = require('../../services/auth')
const { errorMessage } = require('../../utils/format')
const { routeByRole, saveSession } = require('../../utils/auth')

Page({
  data: {
    username: '',
    password: '',
    submitting: false
  },

  onUsernameInput(e) {
    this.setData({ username: e.detail.value })
  },

  onPasswordInput(e) {
    this.setData({ password: e.detail.value })
  },

  // 快速填充Demo账号
  quickFill(e) {
    const role = e.currentTarget.dataset.role
    const accounts = {
      'farmer': { username: 'farmer01', password: '123456' },
      'bank': { username: 'bank01', password: '123456' },
      'alliance': { username: 'alliance01', password: '123456' }
    }
    const acc = accounts[role]
    this.setData({ username: acc.username, password: acc.password })
    wx.showToast({ title: '已填入' + (role==='farmer'?'农户':role==='bank'?'银行':'联盟') + '账号', icon: 'none' })
  },

  doLogin() {
    const { username, password } = this.data
    if (this.data.submitting) return
    if (!username || !password) {
      wx.showToast({ title: '请输入用户名和密码', icon: 'none' })
      return
    }

    this.setData({ submitting: true })
    wx.showLoading({ title: '登录中...' })
    authService.login(username.trim(), password)
      .then((session) => {
        const saved = saveSession(session)
        getApp().globalData.session = saved
        wx.showToast({ title: '登录成功', icon: 'success' })
        setTimeout(() => wx.reLaunch({ url: routeByRole(saved.role) }), 600)
      })
      .catch((error) => {
        wx.showToast({ title: errorMessage(error, '登录失败'), icon: 'none' })
      })
      .then(() => {
        wx.hideLoading()
        this.setData({ submitting: false })
      })
  }
})
