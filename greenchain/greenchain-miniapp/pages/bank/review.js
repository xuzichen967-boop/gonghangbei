const loanService = require('../../services/loan')
const predictionService = require('../../services/prediction')
const { dateTime, errorMessage } = require('../../utils/format')

Page({
  data: {
    app: {},
    loading: true,
    submitting: false,
    predictGap: '',
    predictLoading: false,
    predictError: ''
  },

  onLoad(options) {
    const id = options.id
    this.fetchAppDetail(id)
  },

  fetchAppDetail(id) {
    this.setData({ loading: true })
    loanService.getPendingLoans()
      .then((data) => {
        const found = data.find((item) => String(item.id) === String(id))
        if (!found) throw new Error('申请不存在或已经处理')
        const application = Object.assign({}, found, { createTime: dateTime(found.createTime) })
        this.setData({ app: application })
        this.fetchPrediction(application.farmerId)
      })
      .catch((error) => {
        wx.showToast({ title: errorMessage(error, '申请详情加载失败'), icon: 'none' })
      })
      .then(() => this.setData({ loading: false }))
  },

  fetchPrediction(farmerId) {
    this.setData({ predictLoading: true, predictError: '' })
    predictionService.predictFundGap(farmerId)
      .then((data) => this.setData({ predictGap: data.predicted_gap }))
      .catch(() => this.setData({ predictError: 'AI预测暂不可用，不影响人工审批' }))
      .then(() => this.setData({ predictLoading: false }))
  },

  doApprove() {
    const id = this.data.app.id
    wx.showModal({
      title: '确认通过',
      content: '确定通过该笔贷款申请吗？',
      success: (res) => {
        if (res.confirm) this.submitReview(id, true, '')
      }
    })
  },

  doReject() {
    const id = this.data.app.id
    wx.showModal({
      title: '拒绝申请',
      editable: true,
      placeholderText: '请输入拒绝原因',
      success: (res) => {
        if (res.confirm) this.submitReview(id, false, res.content || '不符合授信条件')
      }
    })
  },

  submitReview(id, approved, reason) {
    if (this.data.submitting) return
    this.setData({ submitting: true })
    wx.showLoading({ title: '提交中...' })
    loanService.review(id, approved, reason)
      .then(() => {
        wx.showToast({ title: approved ? '已通过' : '已拒绝', icon: 'success' })
        setTimeout(() => wx.navigateBack(), 700)
      })
      .catch((error) => {
        wx.showToast({ title: errorMessage(error, '审批提交失败'), icon: 'none' })
      })
      .then(() => {
        wx.hideLoading()
        this.setData({ submitting: false })
      })
  }
})
