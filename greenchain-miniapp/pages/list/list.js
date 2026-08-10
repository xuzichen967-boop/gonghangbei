const loanService = require('../../services/loan')
const { dateTime, errorMessage } = require('../../utils/format')

Page({
  data: {
    loans: [],
    loading: true,
    statusMap: {
      'PENDING': '审批中',
      'APPROVED': '已通过',
      'REJECTED': '已拒绝',
      'DISBURSED': '已放款'
    }
  },

  onShow() {
    this.fetchLoans()
  },

  onPullDownRefresh() {
    this.fetchLoans(() => wx.stopPullDownRefresh())
  },

  fetchLoans(callback) {
    this.setData({ loading: true })
    loanService.getMyLoans()
      .then((data) => {
        const loans = data.map((loan) => Object.assign({}, loan, {
          createTime: dateTime(loan.createTime)
        }))
        this.setData({ loans })
      })
      .catch((error) => {
        wx.showToast({ title: errorMessage(error, '贷款记录加载失败'), icon: 'none' })
      })
      .then(() => {
        this.setData({ loading: false })
        if (callback) callback()
      })
  },

  goApply() {
    wx.switchTab({ url: '/pages/apply/apply' })
  }
})
