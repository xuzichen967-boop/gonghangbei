const STATE_KEY = 'greenchainDemoStateV1'

const accounts = {
  farmer01: { password: '123456', role: 'FARMER', userId: 1, realName: '张三（示范农户）' },
  bank01: { password: '123456', role: 'BANK', userId: 2, realName: '工商银行漳州分行' },
  alliance01: { password: '123456', role: 'ALLIANCE', userId: 3, realName: '浮宫杨梅合作社' }
}

function isoNow() {
  return new Date().toISOString()
}

function addDays(date, days) {
  const result = new Date(date)
  result.setDate(result.getDate() + days)
  return result.toISOString()
}

function initialState() {
  const now = isoNow()
  return {
    nextLoanId: 1002,
    nextPolicyId: 3002,
    alliance: {
      id: 1,
      name: '浮宫杨梅品牌信用共同体',
      region: '福建漳州龙海区浮宫镇',
      isFrozen: false,
      frozenUntil: '',
      totalQuota: 5000
    },
    members: [{
      id: 1,
      farmerId: 1,
      allianceId: 1,
      isCleanCertified: true,
      isBlacklisted: false,
      joinTime: now
    }],
    loans: [{
      id: 1001,
      farmerId: 1,
      amount: 10,
      termDays: 1080,
      purpose: '冷链分拣设备升级',
      productType: 'COLD_CHAIN',
      productName: '绿色冷链专项贷',
      voiceText: '',
      status: 'PENDING',
      rejectReason: '',
      createTime: now
    }],
    policies: [{
      id: 3001,
      farmerId: 1,
      scene: 'TRANSPORT',
      sceneLabel: '运输中断险',
      cargoValue: 12,
      premium: 1080,
      status: 'PROTECTED',
      createTime: now
    }],
    carbon: {
      points: 520,
      level: '绿色先锋',
      annualReduction: 1.86,
      records: [
        { id: 1, title: '新能源冷藏车运输', points: 180, date: now },
        { id: 2, title: '完成绿色项目核验', points: 240, date: now },
        { id: 3, title: '生物防治记录上传', points: 100, date: now }
      ]
    },
    alerts: [{
      id: 1,
      source: '绿色供应链监测',
      message: '浮宫杨梅产区冷链履约情况稳定',
      riskScore: 18,
      sentiment: 'POSITIVE',
      createTime: now
    }]
  }
}

function getState() {
  const saved = wx.getStorageSync(STATE_KEY)
  if (saved && saved.alliance && Array.isArray(saved.loans)) return saved
  const state = initialState()
  wx.setStorageSync(STATE_KEY, state)
  return state
}

function saveState(state) {
  wx.setStorageSync(STATE_KEY, state)
  return state
}

function clone(value) {
  return JSON.parse(JSON.stringify(value))
}

function fail(message, statusCode = 400) {
  return Promise.reject({ statusCode, data: { error: message }, message })
}

function currentSession() {
  return wx.getStorageSync('greenchainSession') || {}
}

function requireRole(role) {
  const session = currentSession()
  if (!session.token) return fail('请先登录', 401)
  if (role && session.role !== role) return fail('无权限执行此操作', 403)
  return null
}

function withLatency(task) {
  return new Promise((resolve, reject) => {
    setTimeout(() => {
      Promise.resolve().then(task).then(resolve).catch(reject)
    }, 80)
  })
}

function route(options) {
  const path = options.path || ''
  const method = (options.method || 'GET').toUpperCase()
  const data = options.data || {}

  if (path === '/auth/login' && method === 'POST') {
    const account = accounts[data.username]
    if (!account || account.password !== data.password) return fail('用户名或密码错误', 401)
    return clone({
      token: `demo-${account.role.toLowerCase()}-${account.userId}`,
      role: account.role,
      userId: account.userId,
      realName: account.realName
    })
  }

  if (path === '/predict' && method === 'POST') {
    const farmerId = Number(data.farmerId || 1)
    return { predicted_gap: Number((10.6 + farmerId * 0.8).toFixed(2)) }
  }

  if (path === '/loan/alliance/check') {
    const denied = requireRole('FARMER')
    if (denied) return denied
    const state = getState()
    return { frozen: state.alliance.isFrozen, canBypass: false }
  }

  if (path === '/loan/apply' && method === 'POST') {
    const denied = requireRole('FARMER')
    if (denied) return denied
    const state = getState()
    if (state.alliance.isFrozen) return fail('所属品牌信用共同体已被冻结，暂无法申请', 403)
    const loan = {
      id: state.nextLoanId++,
      farmerId: Number(currentSession().userId || 1),
      amount: Number(data.amount),
      termDays: Number(data.termDays),
      purpose: data.purpose || '',
      productType: 'COLD_CHAIN',
      productName: '绿色冷链专项贷',
      voiceText: data.voiceText || '',
      status: 'PENDING',
      rejectReason: '',
      createTime: isoNow()
    }
    state.loans.unshift(loan)
    saveState(state)
    return clone(loan)
  }

  if (path === '/loan/quick/apply' && method === 'POST') {
    const denied = requireRole('FARMER')
    if (denied) return denied
    const state = getState()
    if (state.alliance.isFrozen) return fail('所属品牌信用共同体已被冻结，暂无法申请', 403)
    const loan = {
      id: state.nextLoanId++,
      farmerId: Number(currentSession().userId || 1),
      amount: Number(data.amount),
      termDays: Number(data.termDays),
      purpose: data.purpose || '上市季经营周转',
      productType: 'QUICK',
      productName: '上市季极速周转贷',
      voiceText: '',
      status: 'APPROVED',
      rejectReason: '',
      createTime: isoNow()
    }
    state.loans.unshift(loan)
    saveState(state)
    return clone(loan)
  }

  if (path === '/loan/my') {
    const denied = requireRole('FARMER')
    if (denied) return denied
    const farmerId = Number(currentSession().userId || 1)
    return clone(getState().loans.filter((loan) => Number(loan.farmerId) === farmerId))
  }

  if (path === '/loan/pending') {
    const denied = requireRole('BANK')
    if (denied) return denied
    return clone(getState().loans.filter((loan) => loan.status === 'PENDING'))
  }

  const reviewMatch = path.match(/^\/loan\/review\/(\d+)$/)
  if (reviewMatch && method === 'POST') {
    const denied = requireRole('BANK')
    if (denied) return denied
    const state = getState()
    const loan = state.loans.find((item) => String(item.id) === reviewMatch[1])
    if (!loan) return fail('申请不存在', 404)
    loan.status = data.approved ? 'APPROVED' : 'REJECTED'
    loan.rejectReason = data.approved ? '' : (data.rejectReason || '不符合授信条件')
    loan.reviewTime = isoNow()
    saveState(state)
    return clone(loan)
  }

  if (path === '/alliance/list') {
    const denied = requireRole()
    if (denied) return denied
    const alliance = clone(getState().alliance)
    return { alliances: [alliance], frozenCount: alliance.isFrozen ? 1 : 0, totalCount: 1 }
  }

  const membersMatch = path.match(/^\/alliance\/members\/(\d+)$/)
  if (membersMatch) {
    const denied = requireRole()
    if (denied) return denied
    return clone(getState().members.filter((item) => String(item.allianceId) === membersMatch[1]))
  }

  const violationMatch = path.match(/^\/alliance\/violation\/(\d+)$/)
  if (violationMatch && method === 'POST') {
    const denied = requireRole('ALLIANCE')
    if (denied) return denied
    const state = getState()
    state.alliance.isFrozen = true
    state.alliance.frozenUntil = addDays(new Date(), 30)
    const member = state.members.find((item) => String(item.farmerId) === violationMatch[1])
    if (member && data.severity === 'MAJOR') member.isBlacklisted = true
    state.alerts.unshift({
      id: Date.now(),
      source: '品牌信用共同体',
      message: data.description || '成员违规上报',
      riskScore: data.severity === 'MAJOR' ? 86 : 62,
      sentiment: 'NEGATIVE',
      createTime: isoNow()
    })
    saveState(state)
    return { message: '已上报，联盟冻结30天', frozenUntil: state.alliance.frozenUntil }
  }

  if (path === '/alert/recent') {
    const denied = requireRole()
    if (denied) return denied
    return clone(getState().alerts.slice(0, 10))
  }

  if (path === '/insurance/quote' && method === 'POST') {
    const denied = requireRole('FARMER')
    if (denied) return denied
    const rate = data.scene === 'STORAGE' ? 0.007 : 0.009
    return {
      rate,
      premium: Math.round(Number(data.cargoValue || 0) * 10000 * rate),
      compensationRate: data.scene === 'STORAGE' ? 0.7 : 0.8
    }
  }

  if (path === '/insurance/apply' && method === 'POST') {
    const denied = requireRole('FARMER')
    if (denied) return denied
    const state = getState()
    const policy = {
      id: state.nextPolicyId++,
      farmerId: Number(currentSession().userId || 1),
      scene: data.scene,
      sceneLabel: data.scene === 'STORAGE' ? '冷库断电险' : '运输中断险',
      cargoValue: Number(data.cargoValue),
      premium: Number(data.premium),
      status: 'PROTECTED',
      createTime: isoNow()
    }
    state.policies.unshift(policy)
    saveState(state)
    return clone(policy)
  }

  if (path === '/insurance/my') {
    const denied = requireRole('FARMER')
    if (denied) return denied
    return clone(getState().policies)
  }

  if (path === '/carbon/account') {
    const denied = requireRole('FARMER')
    if (denied) return denied
    return clone(getState().carbon)
  }

  if (path === '/carbon/redeem' && method === 'POST') {
    const denied = requireRole('FARMER')
    if (denied) return denied
    const points = Number(data.points || 0)
    const state = getState()
    if (!points || points % 100 !== 0) return fail('积分须按100的整数倍兑换')
    if (state.carbon.points < points) return fail('可用积分不足')
    state.carbon.points -= points
    state.carbon.records.unshift({
      id: Date.now(),
      title: `抵扣贷款利息 ${points / 100} 元`,
      points: -points,
      date: isoNow()
    })
    saveState(state)
    return { points: state.carbon.points, discount: points / 100 }
  }

  return fail(`演示接口未实现：${method} ${path}`, 404)
}

function request(options = {}) {
  return withLatency(() => route(options))
}

function upload(options = {}) {
  if (options.path !== '/asr') return withLatency(() => fail('演示上传接口不存在', 404))
  return withLatency(() => ({ text: '申请十二万元，期限36个月，用于冷链设备采购' }))
}

function reset() {
  const state = initialState()
  saveState(state)
  return clone(state)
}

module.exports = { request, reset, upload }
