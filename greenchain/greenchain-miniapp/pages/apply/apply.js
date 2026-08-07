const asrService = require('../../services/asr')
const loanService = require('../../services/loan')
const { errorMessage } = require('../../utils/format')
const recorderManager = wx.getRecorderManager()

Page({
  data: {
    isRecording: false,
    voiceResult: '',
    parsedAmount: '',
    parsedTerm: '',
    allianceFrozen: false,
    canBypass: false,
    allianceChecked: false,
    allianceError: '',
    submitting: false,
    currentDate: '',
    formData: {
      amount: '',
      term: '',
      termLabel: '',
      purpose: ''
    },
    termOptions: [
      { value: 1080, label: '36个月' },
      { value: 1440, label: '48个月' },
      { value: 1800, label: '60个月' }
    ]
  },

  onLoad() {
    const now = new Date()
    const currentDate = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`
    this.setData({ currentDate })

    recorderManager.onStop((res) => {
      this.setData({ isRecording: false })
      this.uploadAudio(res.tempFilePath)
    })
    recorderManager.onError(() => {
      this.setData({ isRecording: false })
      wx.showToast({ title: '录音失败', icon: 'none' })
    })
  },

  onShow() {
    this.checkAlliance()
  },

  onUnload() {
    if (this.data.isRecording) {
      recorderManager.stop()
    }
  },

  // 检查联盟冻结状态
  checkAlliance() {
    this.setData({ allianceChecked: false, allianceError: '' })
    loanService.checkAlliance()
      .then((data) => {
        this.setData({
          allianceFrozen: Boolean(data.frozen),
          canBypass: Boolean(data.canBypass),
          allianceChecked: true
        })
      })
      .catch((error) => {
        this.setData({
          allianceChecked: true,
          allianceError: errorMessage(error, '联盟状态检查失败')
        })
      })
  },

  onAmountInput(e) {
    this.setData({ 'formData.amount': e.detail.value })
  },

  onTermChange(e) {
    const idx = e.detail.value
    const opt = this.data.termOptions[idx]
    this.setData({
      'formData.term': opt.value,
      'formData.termLabel': opt.label
    })
  },

  onPurposeInput(e) {
    this.setData({ 'formData.purpose': e.detail.value })
  },

  // 长按开始录音
  startVoice() {
    wx.authorize({
      scope: 'scope.record',
      success: () => {
        recorderManager.start({
          duration: 30000,
          sampleRate: 16000,
          format: 'mp3',
          numberOfChannels: 1
        })
        this.setData({ isRecording: true, voiceResult: '', parsedAmount: '', parsedTerm: '' })
        wx.showToast({ title: '正在录音...', icon: 'none' })
      },
      fail: () => {
        wx.showToast({ title: '请授权麦克风权限', icon: 'none' })
      }
    })
  },

  // 松开发送
  stopVoice() {
    if (this.data.isRecording) {
      recorderManager.stop()
    }
  },

  // 上传音频到后端
  uploadAudio(filePath) {
    wx.showLoading({ title: '识别中...' })
    asrService.recognize(filePath)
      .then((result) => {
        if (!result.text) throw new Error('未识别到有效文字')
        this.setData({ voiceResult: result.text })
        this.parseVoice(result.text)
        wx.showToast({ title: '识别成功', icon: 'success' })
      })
      .catch((error) => {
        wx.showToast({ title: errorMessage(error, '语音识别失败'), icon: 'none' })
      })
      .then(() => wx.hideLoading())
  },

  // 从语音文本中解析金额和期限
  parseVoice(text) {
    let amount = ''
    let term = ''
    // 匹配"十万""五万"等中文数字
    const cnNum = { '一':1,'二':2,'两':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9 }
    const cnMatch = text.match(/([一二两三四五六七八九十]+)\s*万/)
    if (cnMatch) {
      const str = cnMatch[1]
      if (str === '十') amount = '10'
      else if (str.startsWith('十')) amount = String(10 + (cnNum[str[1]] || 0))
      else if (str.includes('十')) {
        const parts = str.split('十')
        amount = String((cnNum[parts[0]] || 0) * 10 + (cnNum[parts[1]] || 0))
      }
      else amount = String(cnNum[str] || '')
    }
    // 匹配阿拉伯数字
    const numMatch = text.match(/(\d+)\s*万/)
    if (numMatch) amount = numMatch[1]

    // 匹配期限
    const termMatch = text.match(/(\d+)\s*(个月|月)/)
    if (termMatch) {
      const m = parseInt(termMatch[1])
      term = m + '个月'
      // 自动匹配termOptions
      const opts = this.data.termOptions
      const found = opts.find(o => o.value === m * 30)
      if (found) {
        this.setData({ 'formData.term': found.value, 'formData.termLabel': found.label })
      }
    }

    this.setData({
      parsedAmount: amount,
      parsedTerm: term,
      'formData.amount': amount || this.data.formData.amount
    })
  },

  // 提交表单
  submitForm(e) {
    if (this.data.submitting) return
    const { amount, term, purpose } = this.data.formData
    if (!amount) return wx.showToast({ title: '请输入金额', icon: 'none' })
    if (!term) return wx.showToast({ title: '请选择期限', icon: 'none' })
    if (!purpose) return wx.showToast({ title: '请输入用途', icon: 'none' })

    if (!this.data.allianceChecked) {
      return wx.showToast({ title: '正在检查联盟状态', icon: 'none' })
    }
    if (this.data.allianceError) {
      return wx.showToast({ title: '请先重试联盟状态检查', icon: 'none' })
    }

    const selectedTerm = this.data.formData.termLabel
    wx.showModal({
      title: '确认申请资料',
      content: `申请金额：${amount}万元\n借款期限：${selectedTerm}\n贷款用途：${purpose.trim()}`,
      confirmText: '确认提交',
      confirmColor: '#C7000B',
      success: (result) => {
        if (!result.confirm) return
        this.submitApplication({ amount, term, purpose })
      }
    })
  },

  submitApplication({ amount, term, purpose }) {
    this.setData({ submitting: true })
    wx.showLoading({ title: '提交中...' })
    loanService.apply({
        amount: parseFloat(amount),
        termDays: parseInt(term),
        purpose: purpose.trim(),
        voiceText: this.data.voiceResult || ''
      })
      .then(() => {
        wx.showToast({ title: '申请提交成功', icon: 'success' })
        setTimeout(() => wx.switchTab({ url: '/pages/list/list' }), 700)
      })
      .catch((error) => {
        wx.showToast({ title: errorMessage(error, '提交失败'), icon: 'none' })
      })
      .then(() => {
        wx.hideLoading()
        this.setData({ submitting: false })
      })
  },

  goQuickLoan() {
    wx.navigateTo({ url: '/pages/quickloan/quickloan' })
  },

  backToProducts() {
    wx.switchTab({ url: '/pages/home/home' })
  }
})
