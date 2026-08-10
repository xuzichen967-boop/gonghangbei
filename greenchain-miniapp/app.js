const { getSession } = require('./utils/auth')

App({
  onLaunch() {
    const session = getSession()
    this.globalData.session = session
    if (!session.token) {
      wx.reLaunch({ url: '/pages/login/login' })
    }
  },
  globalData: {
    session: {}
  }
})
