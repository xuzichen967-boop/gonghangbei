const carbonService = require('../../services/carbon')
const { dateTime, errorMessage } = require('../../utils/format')

Page({
  data: { account: null, loading: true, redeeming: false },
  onShow() { this.fetchAccount() },
  fetchAccount() {
    this.setData({ loading: true })
    carbonService.getAccount().then((account) => {
      account.records = (account.records || []).map((item) => Object.assign({}, item, { date: dateTime(item.date) }))
      account.interestOffset = (Number(account.points || 0) / 100).toFixed(2)
      this.setData({ account })
    }).catch((error) => wx.showToast({ title: errorMessage(error, '积分加载失败'), icon: 'none' }))
      .then(() => this.setData({ loading: false }))
  },
  redeem() {
    if (!this.data.account || this.data.account.points < 100 || this.data.redeeming) return
    wx.showModal({
      title: '积分抵扣', content: '使用100积分抵扣1元贷款利息？', confirmText: '确认抵扣', confirmColor: '#C7000B',
      success: (res) => { if (res.confirm) this.doRedeem() }
    })
  },
  doRedeem() {
    this.setData({ redeeming: true })
    carbonService.redeem(100).then(() => { wx.showToast({ title: '已抵扣1元利息', icon: 'success' }); this.fetchAccount() })
      .catch((error) => wx.showToast({ title: errorMessage(error, '兑换失败'), icon: 'none' }))
      .then(() => this.setData({ redeeming: false }))
  }
})
