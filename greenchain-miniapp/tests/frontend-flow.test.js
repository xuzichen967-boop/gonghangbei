const path = require('path')

const projectRoot = path.resolve(__dirname, '..')
const storage = {}
const uiEvents = []

function wait(ms = 160) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

function setByPath(target, key, value) {
  const parts = key.split('.')
  let cursor = target
  parts.slice(0, -1).forEach((part) => {
    if (!cursor[part] || typeof cursor[part] !== 'object') cursor[part] = {}
    cursor = cursor[part]
  })
  cursor[parts[parts.length - 1]] = value
}

const recorder = {
  onStop(handler) { this.stopHandler = handler },
  onError(handler) { this.errorHandler = handler },
  start() {},
  stop() {
    if (this.stopHandler) this.stopHandler({ tempFilePath: 'demo.mp3' })
  }
}

global.wx = {
  authorize({ success }) { success() },
  getRecorderManager() { return recorder },
  getStorageSync(key) { return storage[key] },
  setStorageSync(key, value) { storage[key] = value },
  removeStorageSync(key) { delete storage[key] },
  showToast(payload) { uiEvents.push({ type: 'toast', payload }) },
  showLoading(payload) { uiEvents.push({ type: 'loading', payload }) },
  hideLoading() {},
  showModal(payload) {
    uiEvents.push({ type: 'modal', payload })
    payload.success({ confirm: true, content: payload.editable ? '风险指标未达标' : '' })
  },
  reLaunch(payload) { uiEvents.push({ type: 'reLaunch', payload }) },
  switchTab(payload) { uiEvents.push({ type: 'switchTab', payload }) },
  navigateTo(payload) { uiEvents.push({ type: 'navigateTo', payload }) },
  navigateBack() { uiEvents.push({ type: 'navigateBack' }) },
  stopPullDownRefresh() {}
}

global.getApp = () => ({ globalData: { session: storage.greenchainSession || {} } })

function loadPage(relativePath) {
  let definition
  global.Page = (config) => { definition = config }
  const file = path.join(projectRoot, relativePath)
  delete require.cache[require.resolve(file)]
  require(file)
  const instance = {}
  Object.keys(definition).forEach((key) => {
    instance[key] = key === 'data'
      ? JSON.parse(JSON.stringify(definition.data))
      : definition[key]
  })
  instance.setData = (changes) => {
    Object.keys(changes).forEach((key) => setByPath(instance.data, key, changes[key]))
  }
  return instance
}

function assert(condition, message) {
  if (!condition) throw new Error(message)
}

async function loginAs(username, role) {
  const page = loadPage('pages/login/login.js')
  page.setData({ username, password: '123456' })
  page.doLogin()
  await wait(180)
  assert(storage.greenchainSession.role === role, `${role} 登录失败`)
  return page
}

async function run() {
  const mockServer = require(path.join(projectRoot, 'mocks/server'))
  mockServer.reset()

  await loginAs('farmer01', 'FARMER')

  const homePage = loadPage('pages/home/home.js')
  homePage.onShow()
  await wait(220)
  assert(homePage.data.products.length === 4, '产品首页未展示完整四项服务')
  assert(homePage.data.carbon && homePage.data.carbon.points === 520, '产品首页碳积分摘要加载失败')

  const quickPage = loadPage('pages/quickloan/quickloan.js')
  quickPage.onLoad()
  await wait()
  quickPage.onAmountInput({ detail: { value: '6' } })
  quickPage.onTermChange({ detail: { value: 1 } })
  quickPage.onPurposeInput({ detail: { value: '采摘包装周转' } })
  quickPage.submit()
  await wait(220)

  const insurancePage = loadPage('pages/insurance/insurance.js')
  insurancePage.onShow()
  await wait()
  insurancePage.onValueInput({ detail: { value: '15' } })
  insurancePage.onSceneChange({ currentTarget: { dataset: { index: 1 } }, detail: {} })
  await wait()
  assert(insurancePage.data.quote && insurancePage.data.quote.premium > 0, '冷链品质险试算失败')
  insurancePage.submit()
  await wait(220)
  assert(insurancePage.data.policies.length > 0, '冷链品质险投保记录未生成')

  const carbonPage = loadPage('pages/carbon/carbon.js')
  carbonPage.onShow()
  await wait()
  const initialPoints = carbonPage.data.account.points
  carbonPage.redeem()
  await wait(220)
  assert(carbonPage.data.account.points === initialPoints - 100, '碳积分利息抵扣失败')

  const applyPage = loadPage('pages/apply/apply.js')
  applyPage.onLoad()
  applyPage.onShow()
  await wait()
  assert(applyPage.data.allianceChecked && !applyPage.data.allianceFrozen, '联盟资格检查失败')
  applyPage.onAmountInput({ detail: { value: '12' } })
  applyPage.onTermChange({ detail: { value: 0 } })
  applyPage.onPurposeInput({ detail: { value: '采购冷链设备' } })
  applyPage.submitForm()
  await wait(220)

  const listPage = loadPage('pages/list/list.js')
  listPage.onShow()
  await wait()
  const submitted = listPage.data.loans.find((item) => item.amount === 12)
  assert(submitted && submitted.status === 'PENDING', '农户申请未进入贷款列表')
  const quickLoan = listPage.data.loans.find((item) => item.productType === 'QUICK')
  assert(quickLoan && quickLoan.status === 'APPROVED', '极速周转贷未自动审批通过')

  await loginAs('bank01', 'BANK')
  const dashboard = loadPage('pages/bank/dashboard.js')
  dashboard.onLoad()
  dashboard.onShow()
  await wait(220)
  assert(dashboard.data.pendingLoans.some((item) => item.id === submitted.id), '银行端未看到待审批申请')
  dashboard.setData({ predictFarmerId: '1' })
  dashboard.doPredict()
  await wait()
  assert(dashboard.data.predictResult !== '', 'AI 预测结果未显示')

  const reviewPage = loadPage('pages/bank/review.js')
  reviewPage.onLoad({ id: submitted.id })
  await wait(220)
  assert(reviewPage.data.app.id === submitted.id, '审批详情未加载')
  reviewPage.doApprove()
  await wait(220)
  dashboard.onUnload()

  await loginAs('farmer01', 'FARMER')
  listPage.onShow()
  await wait()
  assert(listPage.data.loans.find((item) => item.id === submitted.id).status === 'APPROVED', '审批结果未同步到农户端')

  await loginAs('alliance01', 'ALLIANCE')
  const alliancePage = loadPage('pages/alliance/members.js')
  alliancePage.onLoad()
  await wait(220)
  assert(alliancePage.data.members.length > 0, '联盟成员未加载')
  alliancePage.setData({
    violationFarmerId: '1',
    violationDesc: '未按规范记录冷链温度',
    severityValue: 'MAJOR',
    severityLabel: '严重'
  })
  alliancePage.submitViolation()
  await wait(220)

  await loginAs('farmer01', 'FARMER')
  applyPage.checkAlliance()
  await wait()
  assert(applyPage.data.allianceFrozen, '联盟冻结状态未同步到申请页')

  const result = {
    result: 'passed',
    submittedLoanId: submitted.id,
    approvedStatus: listPage.data.loans.find((item) => item.id === submitted.id).status,
    predictedGap: dashboard.data.predictResult,
    allianceFrozen: applyPage.data.allianceFrozen,
    quickLoanStatus: quickLoan.status,
    policyCount: insurancePage.data.policies.length,
    carbonPoints: carbonPage.data.account.points,
    uiEventCount: uiEvents.length
  }
  console.log(JSON.stringify(result, null, 2))
}

run().catch((error) => {
  console.error(error.stack || error)
  process.exit(1)
})
