const BASE_URL = '/api'
const DEFAULT_TIMEOUT = 30000

const request = (options) => {
  return new Promise((resolve, reject) => {
    uni.request({
      url: `${BASE_URL}${options.url}`,
      method: options.method || 'GET',
      data: options.data || {},
      timeout: options.timeout || DEFAULT_TIMEOUT,
      header: {
        'Content-Type': options.contentType || 'application/json',
        'Authorization': `Bearer ${uni.getStorageSync('token') || ''}`
      },
      success: (res) => {
        if (res.statusCode === 200) {
          if (res.data.code === 0) {
            resolve(res.data.data)
          } else {
            uni.showToast({ title: res.data.message || '请求失败', icon: 'none' })
            reject(res.data)
          }
        } else {
          uni.showToast({ title: '网络错误', icon: 'none' })
          reject(res)
        }
      },
      fail: (err) => {
        uni.showToast({ title: '网络连接失败', icon: 'none' })
        reject(err)
      }
    })
  })
}

export const get = (url, data) => request({ url, method: 'GET', data })
export const post = (url, data, contentType) => request({ url, method: 'POST', data, contentType })
export const upload = (url, filePaths, formData = {}) => {
  return new Promise((resolve, reject) => {
    const token = uni.getStorageSync('token') || ''
    const paths = Array.isArray(filePaths) ? filePaths : [filePaths]

    if (typeof window !== 'undefined' && typeof FormData !== 'undefined') {
      uploadWithFetch(url, paths, formData, token).then(resolve).catch((err) => {
        uni.showToast({ title: err.message || '上传失败', icon: 'none' })
        reject(err)
      })
      return
    }

    uni.uploadFile({
      url: `${BASE_URL}${url}`,
      filePath: paths[0],
      name: 'photos',
      formData,
      timeout: DEFAULT_TIMEOUT,
      header: { 'Authorization': `Bearer ${token}` },
      success: (res) => {
        const data = JSON.parse(res.data)
        if (data.code === 0) resolve(data.data)
        else { uni.showToast({ title: data.message || '上传失败', icon: 'none' }); reject(data) }
      },
      fail: reject
    })
  })
}

async function uploadWithFetch(url, filePaths, formData, token) {
  const body = new FormData()
  Object.entries(formData || {}).forEach(([key, value]) => {
    if (value !== undefined && value !== null) body.append(key, String(value))
  })

  for (let index = 0; index < filePaths.length; index++) {
    const filePath = filePaths[index]
    const response = await fetch(filePath)
    if (!response.ok) throw new Error('读取本地照片失败')
    const blob = await response.blob()
    const ext = blob.type === 'image/png' ? 'png' : 'jpg'
    body.append('photos', blob, `face_${index + 1}.${ext}`)
  }

  const response = await fetch(`${BASE_URL}${url}`, {
    method: 'POST',
    body,
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  })
  let payload = null
  try {
    payload = await response.json()
  } catch (err) {
    throw new Error('上传响应格式错误')
  }
  if (!response.ok || payload.code !== 0) {
    throw new Error(payload.detail || payload.message || '上传失败')
  }
  return payload.data
}

export default request
