const { request } = require('../utils/request')

function getRecent() {
  return request({ path: '/alert/recent' })
}

module.exports = { getRecent }
