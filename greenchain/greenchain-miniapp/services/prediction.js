const { AI_BASE_URL } = require('../config/env')
const { request } = require('../utils/request')

// 临时 Demo 特征。后端接入真实历史数据后，前端只保留 farmerId。
function createDemoFeatureSequence() {
  const base = [50, 10, 28, 150, 110, 0, 5, 3, 2, 1]
  return Array.from({ length: 30 }, (_, index) => {
    const row = base.slice()
    row[0] += index * 0.2
    row[2] += (index % 5) * 0.1
    return row
  })
}

function predictFundGap(farmerId) {
  return request({
    baseUrl: AI_BASE_URL,
    path: '/predict',
    method: 'POST',
    auth: false,
    data: {
      farmerId: Number(farmerId),
      features: createDemoFeatureSequence()
    }
  })
}

module.exports = {
  createDemoFeatureSequence,
  predictFundGap
}
