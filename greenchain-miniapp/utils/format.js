function dateTime(value) {
  if (!value) return ''
  return String(value).replace('T', ' ').substring(0, 16)
}

function errorMessage(error, fallback = '操作失败，请稍后重试') {
  if (!error) return fallback
  if (typeof error === 'string') return error
  return error.message || (error.data && error.data.error) || fallback
}

module.exports = {
  dateTime,
  errorMessage
}
