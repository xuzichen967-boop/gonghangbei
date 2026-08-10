const { upload } = require('../utils/request')

function recognize(filePath) {
  return upload({ path: '/asr', filePath, name: 'audio' })
}

module.exports = { recognize }
