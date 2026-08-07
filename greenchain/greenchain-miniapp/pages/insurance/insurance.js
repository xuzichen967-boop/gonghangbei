const insuranceService = require('../../services/insurance')
const { errorMessage } = require('../../utils/format')

Page({
  data: {
    scenes: [
      { value: 'TRANSPORT', label: '运输中断险', desc: '温度超标≥2小时，按货值80%赔付' },
      { value: 'STORAGE', label: '冷库断电险', desc: '断电超过4小时，按库存价值70%赔付' }
    ],
    sceneIndex: 0,
    cargoValue: '',
    quote: null,
    policies: [],
    submitting: false
  },
  onShow() { this.fetchPolicies() },
  fetchPolicies() {
    insuranceService.getMyPolicies().then((policies) => this.setData({ policies })).catch(() => null)
  },
  onSceneChange(e) {
    const datasetIndex = e.currentTarget && e.currentTarget.dataset
      ? e.currentTarget.dataset.index
      : undefined
    const index = datasetIndex !== undefined ? datasetIndex : e.detail.value
    this.setData({ sceneIndex: Number(index), quote: null })
    this.calculate()
  },
  onValueInput(e) { this.setData({ cargoValue: e.detail.value, quote: null }) },
  calculate() {
    if (!this.data.cargoValue) return
    const scene = this.data.scenes[this.data.sceneIndex].value
    insuranceService.quote({ scene, cargoValue: Number(this.data.cargoValue) })
      .then((quote) => this.setData({ quote }))
      .catch((error) => wx.showToast({ title: errorMessage(error, '试算失败'), icon: 'none' }))
  },
  submit() {
    if (!this.data.quote || this.data.submitting) return wx.showToast({ title: '请先完成保费试算', icon: 'none' })
    const scene = this.data.scenes[this.data.sceneIndex]
    wx.showModal({
      title: '确认投保',
      content: `${scene.label}\n保障货值：${this.data.cargoValue}万元\n预计保费：${this.data.quote.premium}元`,
      confirmText: '确认投保', confirmColor: '#C7000B',
      success: (res) => { if (res.confirm) this.doSubmit(scene.value) }
    })
  },
  doSubmit(scene) {
    this.setData({ submitting: true })
    insuranceService.apply({ scene, cargoValue: Number(this.data.cargoValue), premium: this.data.quote.premium })
      .then(() => { wx.showToast({ title: '投保成功', icon: 'success' }); this.setData({ cargoValue: '', quote: null }); this.fetchPolicies() })
      .catch((error) => wx.showToast({ title: errorMessage(error, '投保失败'), icon: 'none' }))
      .then(() => this.setData({ submitting: false }))
  }
})
