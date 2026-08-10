const { request } = require('../utils/request')

function getAccount() {
  return request({ path: '/carbon/account' })
}

function redeem(points) {
  return request({ path: '/carbon/redeem', method: 'POST', data: { points } })
}

module.exports = { getAccount, redeem }
