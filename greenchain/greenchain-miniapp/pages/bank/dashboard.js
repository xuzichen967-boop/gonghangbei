const alertService = require('../../services/alert')
const allianceService = require('../../services/alliance')
const loanService = require('../../services/loan')
const predictionService = require('../../services/prediction')
const { dateTime, errorMessage } = require('../../utils/format')

Page({
  data: {
    currentTime: '',
    pendingCount: 0,
    alertCount: 0,
    frozenCount: 0,
    allianceCount: 0,
    pendingLoans: [],
    recentAlerts: [],
    alliances: [],
    predictFarmerId: '',
    predictResult: '',
    predictLoading: false,
    predictError: ''
  },

  onLoad() {
    this.updateTime()
    // 每30秒自动刷新
    this.timer = setInterval(() => {
      this.updateTime()
      this.fetchAll()
    }, 30000)
  },

  onShow() {
    this.fetchAll()
  },

  onUnload() {
    if (this.timer) clearInterval(this.timer)
  },

  onPullDownRefresh() {
    this.fetchAll(() => wx.stopPullDownRefresh())
  },

  updateTime() {
    const now = new Date()
    const str = `${now.getFullYear()}-${String(now.getMonth()+1).padStart(2,'0')}-${String(now.getDate()).padStart(2,'0')} ${String(now.getHours()).padStart(2,'0')}:${String(now.getMinutes()).padStart(2,'0')}`
    this.setData({ currentTime: str })
  },

  fetchAll(callback) {
    const pendingTask = loanService.getPendingLoans()
      .then((data) => {
        const loans = data.map((loan) => Object.assign({}, loan, {
          createTime: dateTime(loan.createTime)
        }))
        this.setData({ pendingLoans: loans, pendingCount: loans.length })
      })
      .catch(() => null)

    const alertTask = alertService.getRecent()
      .then((data) => this.setData({ recentAlerts: data, alertCount: data.length }))
      .catch(() => null)

    const allianceTask = allianceService.getAll()
      .then((data) => {
        const alliances = (data.alliances || []).map((item) => Object.assign({}, item, {
          frozenUntil: dateTime(item.frozenUntil)
        }))
        this.setData({
          alliances,
          allianceCount: data.totalCount || alliances.length,
          frozenCount: data.frozenCount || 0
        })
      })
      .catch(() => null)

    Promise.all([pendingTask, alertTask, allianceTask]).then(() => {
      if (callback) callback()
    })
  },

  goReview(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/bank/review?id=${id}` })
  },

  onPredictIdInput(e) {
    this.setData({ predictFarmerId: e.detail.value })
  },

  doPredict() {
    const fid = this.data.predictFarmerId
    if (this.data.predictLoading) return
    if (!fid) return wx.showToast({ title:'请输入农户ID', icon:'none' })

    this.setData({ predictLoading: true, predictResult: '', predictError: '' })
    wx.showLoading({ title:'预测中...' })
    predictionService.predictFundGap(fid)
      .then((data) => {
        this.setData({ predictResult: data.predicted_gap })
      })
      .catch((error) => {
        const message = errorMessage(error, '预测服务暂不可用')
        this.setData({ predictError: message })
        wx.showToast({ title: message, icon: 'none' })
      })
      .then(() => {
        wx.hideLoading()
        this.setData({ predictLoading: false })
      })
  }
})
