// 本地开发默认值。真机联调时只需把 HOST 改成电脑的局域网 IP。
const HOST = '127.0.0.1'

module.exports = {
  // 没有 AppID 或后端环境时保持 true；正式联调时改为 false。
  DEMO_MODE: true,
  API_BASE_URL: `http://${HOST}:8080/api`,
  AI_BASE_URL: `http://${HOST}:5000`,
  REQUEST_TIMEOUT: 10000
}
