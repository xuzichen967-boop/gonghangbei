const allianceService = require('../../services/alliance')
const carbonService = require('../../services/carbon')
const insuranceService = require('../../services/insurance')
const loanService = require('../../services/loan')

Page({
  data: {
    loading: true,
    alliance: null,
    carbon: null,
    loanCount: 0,
    policyCount: 0,
    products: [
      { code: '01', name: '绿色冷链专项贷', desc: '冷库、预冷设备及新能源冷藏车融资', meta: '最高20万元 · 3–5年', route: '/pages/apply/apply' },
      { code: '02', name: '上市季极速周转贷', desc: '采摘、包装及冷链运费短期周转', meta: '最高10万元 · T+0审批', route: '/pages/quickloan/quickloan' },
      { code: '03', name: '冷链品质险', desc: '运输中断与冷库断电风险保障', meta: 'IoT核验 · 自动定损', route: '/pages/insurance/insurance' },
      { code: '04', name: '绿色碳积分', desc: '绿色生产行为积分与利息抵扣', meta: '100积分抵扣1元', route: '/pages/carbon/carbon' }
    ]
  },

  onShow() {
    this.fetchSummary()
  },

  fetchSummary() {
    this.setData({ loading: true })
    Promise.all([
      allianceService.getAll().catch(() => ({ alliances: [] })),
      carbonService.getAccount().catch(() => null),
      loanService.getMyLoans().catch(() => []),
      insuranceService.getMyPolicies().catch(() => [])
    ]).then(([allianceData, carbon, loans, policies]) => {
      this.setData({
        alliance: (allianceData.alliances || [])[0] || null,
        carbon,
        loanCount: loans.length,
        policyCount: policies.length
      })
    }).then(() => this.setData({ loading: false }))
  },

  openProduct(e) {
    wx.navigateTo({ url: e.currentTarget.dataset.route })
  },

  openLoans() {
    wx.switchTab({ url: '/pages/list/list' })
  }
})
