import { upload, post, get } from './request'

// Upload photos (3-5 bare-face photos)
export function uploadPhotos(filePaths, userId = 'test_user') {
  return upload('/upload', filePaths, { user_id: userId })
}

// Start AI analysis
export function startAnalysis(taskId) {
  return post('/analysis/start', {
    task_id: taskId,
    pupilColor: 'dark_brown',
    pupilClarity: 'medium'
  })
}

// Poll analysis result
export function getAnalysisResult(taskId) {
  return get('/analysis/result', { task_id: taskId })
}

// Poll with interval until complete
export function pollAnalysisResult(taskId, onProgress, interval = 2000) {
  return new Promise((resolve, reject) => {
    const timer = setInterval(async () => {
      try {
        const result = await getAnalysisResult(taskId)
        if (result.status === 'completed') {
          clearInterval(timer)
          resolve(result.result)
        } else if (result.status === 'failed') {
          clearInterval(timer)
          reject(new Error('分析失败'))
        } else if (result.status === 'needs_eye_features') {
          clearInterval(timer)
          reject(new Error(result.message || '需要补充眼部信息'))
        } else {
          onProgress && onProgress(result.progress || 0)
        }
      } catch (err) {
        clearInterval(timer)
        reject(err)
      }
    }, interval)
  })
}
