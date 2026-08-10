const { request } = require('../utils/request')

function login(username, password) {
  return request({
    path: '/auth/login',
    method: 'POST',
    auth: false,
    data: { username, password }
  })
}

module.exports = { login }
