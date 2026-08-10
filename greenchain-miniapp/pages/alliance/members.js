const alertService = require('../../services/alert')
const allianceService = require('../../services/alliance')
const { dateTime, errorMessage } = require('../../utils/format')

Page({
  data: {
    alliance: null,
    members: [],
    recentAlerts: [],
    loading: true,
    submitting: false,
    violationFarmerId: '',
    violationDesc: '',
    severityOptions: ['MINOR', 'MAJOR'],
    severityLabel: '',
    severityValue: ''
  },

  onLoad() {
    this.fetchAlliance()
  },

  onPullDownRefresh() {
    this.fetchAlliance(() => wx.stopPullDownRefresh())
  },

  fetchAlliance(callback) {
    this.setData({ loading: true })
    const allianceTask = allianceService.getAll()
      .then((data) => {
        const first = (data.alliances || [])[0]
        if (!first) {
          this.setData({ alliance: null, members: [] })
          return null
        }
        const alliance = Object.assign({}, first, { frozenUntil: dateTime(first.frozenUntil) })
        this.setData({ alliance })
        return allianceService.getMembers(alliance.id)
          .then((members) => this.setData({ members }))
      })
      .catch((error) => {
        wx.showToast({ title: errorMessage(error, '联盟信息加载失败'), icon: 'none' })
      })

    const alertTask = alertService.getRecent()
      .then((data) => this.setData({ recentAlerts: data.slice(0, 10) }))
      .catch(() => this.setData({ recentAlerts: [] }))

    Promise.all([allianceTask, alertTask]).then(() => {
      this.setData({ loading: false })
      if (callback) callback()
    })
  },

  onVfIdInput(e) { this.setData({ violationFarmerId: e.detail.value }) },
  onVfDescInput(e) { this.setData({ violationDesc: e.detail.value }) },

  onSeverityChange(e) {
    const idx = e.detail.value
    const val = this.data.severityOptions[idx]
    this.setData({ severityValue: val, severityLabel: val==='MINOR'?'轻微':'严重' })
  },

  submitViolation() {
    const { violationFarmerId, violationDesc, severityValue } = this.data
    if (this.data.submitting) return
    if (!violationFarmerId) return wx.showToast({ title:'请输入农户ID', icon:'none' })
    if (!violationDesc) return wx.showToast({ title:'请输入违规描述', icon:'none' })
    if (!severityValue) return wx.showToast({ title:'请选择严重程度', icon:'none' })

    wx.showModal({
      title: '确认上报',
      content: '上报后将冻结该联盟30天，确定吗？',
      success: (res) => {
        if (!res.confirm) return
        this.setData({ submitting: true })
        wx.showLoading({ title:'提交中...' })
        allianceService.reportViolation(violationFarmerId, violationDesc.trim(), severityValue)
          .then(() => {
            wx.showToast({ title:'已上报，联盟已冻结', icon:'success' })
            this.setData({ violationFarmerId:'', violationDesc:'', severityValue:'', severityLabel:'' })
            setTimeout(() => this.fetchAlliance(), 700)
          })
          .catch((error) => {
            wx.showToast({ title: errorMessage(error, '违规上报失败'), icon:'none' })
          })
          .then(() => {
            wx.hideLoading()
            this.setData({ submitting: false })
          })
      }
    })
  }
})
