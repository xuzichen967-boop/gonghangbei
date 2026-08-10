const { request } = require('../utils/request')

function getAll() {
  return request({ path: '/alliance/list' })
}

function getMembers(allianceId) {
  return request({ path: `/alliance/members/${allianceId}` })
}

function reportViolation(farmerId, description, severity) {
  return request({
    path: `/alliance/violation/${farmerId}`,
    method: 'POST',
    data: { description, severity }
  })
}

module.exports = {
  getAll,
  getMembers,
  reportViolation
}
