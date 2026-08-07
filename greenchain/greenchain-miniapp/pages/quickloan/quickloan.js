const loanService = require('../../services/loan')
const predictionService = require('../../services/prediction')
const { errorMessage } = require('../../utils/format')

Page({
  data: {
    amount: '', purpose: '上市季经营周转', termDays: '', termLabel: '',
    terms: [{ value: 7, label: '7天' }, { value: 14, label: '14天' }, { value: 30, label: '30天' }],
    predictedGap: '', predicting: true, submitting: false
  },
  onLoad() {
    predictionService.predictFundGap(1).then((data) => {
      this.setData({ predictedGap: data.predicted_gap, predicting: false })
    }).catch(() => this.setData({ predicting: false }))
  },
  onAmountInput(e) { this.setData({ amount: e.detail.value }) },
  onPurposeInput(e) { this.setData({ purpose: e.detail.value }) },
  onTermChange(e) {
    const term = this.data.terms[e.detail.value]
    this.setData({ termDays: term.value, termLabel: term.label })
  },
  submit() {
    if (this.data.submitting) return
    if (!this.data.amount || !this.data.termDays || !this.data.purpose) return wx.showToast({ title: '请完整填写申请信息', icon: 'none' })
    wx.showModal({
      title: '确认极速借款',
      content: `借款金额：${this.data.amount}万元\n借款期限：${this.data.termLabel}\n按日计息，随借随还`,
      confirmText: '确认申请', confirmColor: '#C7000B',
      success: (res) => { if (res.confirm) this.doSubmit() }
    })
  },
  doSubmit() {
    this.setData({ submitting: true })
    loanService.applyQuick({ amount: Number(this.data.amount), termDays: this.data.termDays, purpose: this.data.purpose.trim() })
      .then(() => { wx.showToast({ title: '自动审批通过', icon: 'success' }); setTimeout(() => wx.switchTab({ url: '/pages/list/list' }), 700) })
      .catch((error) => wx.showToast({ title: errorMessage(error, '申请失败'), icon: 'none' }))
      .then(() => this.setData({ submitting: false }))
  }
})
