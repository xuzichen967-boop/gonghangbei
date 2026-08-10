const { request } = require('../utils/request')

function quote(payload) {
  return request({ path: '/insurance/quote', method: 'POST', data: payload })
}

function apply(payload) {
  return request({ path: '/insurance/apply', method: 'POST', data: payload })
}

function getMyPolicies() {
  return request({ path: '/insurance/my' })
}

module.exports = { apply, getMyPolicies, quote }
