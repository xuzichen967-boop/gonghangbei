const { request } = require('../utils/request')

function apply(payload) {
  return request({ path: '/loan/apply', method: 'POST', data: payload })
}

function applyQuick(payload) {
  return request({ path: '/loan/quick/apply', method: 'POST', data: payload })
}

function checkAlliance() {
  return request({ path: '/loan/alliance/check' })
}

function getMyLoans() {
  return request({ path: '/loan/my' })
}

function getPendingLoans() {
  return request({ path: '/loan/pending' })
}

function review(applicationId, approved, rejectReason = '') {
  return request({
    path: `/loan/review/${applicationId}`,
    method: 'POST',
    data: { approved, rejectReason }
  })
}

module.exports = {
  apply,
  applyQuick,
  checkAlliance,
  getMyLoans,
  getPendingLoans,
  review
}
