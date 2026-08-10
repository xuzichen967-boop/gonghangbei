const { API_BASE_URL, DEMO_MODE, REQUEST_TIMEOUT } = require('../config/env')
const { clearSession, getToken } = require('./auth')
const mockServer = require('../mocks/server')

let redirectingToLogin = false

function redirectToLogin() {
  if (redirectingToLogin) return
  redirectingToLogin = true
  clearSession()
  wx.showToast({ title: '登录已失效，请重新登录', icon: 'none' })
  setTimeout(() => {
    wx.reLaunch({
      url: '/pages/login/login',
      complete: () => { redirectingToLogin = false }
    })
  }, 500)
}

function normalizeError(res, fallback) {
  const data = res && res.data
  const message = data && (data.error || data.message)
  return {
    statusCode: (res && res.statusCode) || 0,
    data,
    message: message || fallback || '请求失败'
  }
}

function request(options = {}) {
  if (DEMO_MODE) return mockServer.request(options)

  const authRequired = options.auth !== false
  const token = getToken()
  const headers = Object.assign(
    { 'Content-Type': 'application/json' },
    options.header || {}
  )

  if (authRequired && token) headers.Authorization = `Bearer ${token}`

  return new Promise((resolve, reject) => {
    wx.request({
      url: `${options.baseUrl || API_BASE_URL}${options.path || ''}`,
      method: options.method || 'GET',
      data: options.data,
      header: headers,
      timeout: options.timeout || REQUEST_TIMEOUT,
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data)
          return
        }
        if (res.statusCode === 401 && authRequired) redirectToLogin()
        reject(normalizeError(res, `请求失败（${res.statusCode}）`))
      },
      fail: (err) => reject({
        statusCode: 0,
        data: err,
        message: '网络连接失败，请检查服务地址'
      })
    })
  })
}

function upload(options = {}) {
  if (DEMO_MODE) return mockServer.upload(options)

  const token = getToken()
  const headers = Object.assign({}, options.header || {})
  if (options.auth !== false && token) headers.Authorization = `Bearer ${token}`

  return new Promise((resolve, reject) => {
    wx.uploadFile({
      url: `${options.baseUrl || API_BASE_URL}${options.path || ''}`,
      filePath: options.filePath,
      name: options.name || 'file',
      formData: options.formData || {},
      header: headers,
      timeout: options.timeout || REQUEST_TIMEOUT,
      success: (res) => {
        let data = res.data
        try { data = JSON.parse(res.data) } catch (e) {}
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(data)
          return
        }
        if (res.statusCode === 401 && options.auth !== false) redirectToLogin()
        reject(normalizeError({ statusCode: res.statusCode, data }, '上传失败'))
      },
      fail: (err) => reject({ statusCode: 0, data: err, message: '文件上传失败' })
    })
  })
}

module.exports = {
  request,
  upload
}
