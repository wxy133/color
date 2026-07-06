import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAnalysisStore = defineStore('analysis', () => {
  // State
  const taskId = ref(null)
  const analysisResult = ref(null)
  const skinType = ref(null)
  const uploadedPhotos = ref([])
  const analysisStatus = ref('idle') // idle | uploading | analyzing | completed | failed
  const analysisProgress = ref(0)

  // Getters
  const hasResult = () => !!analysisResult.value
  const resultSkinType = () => analysisResult.value?.skin_type || null

  // Actions
  function setTaskId(id) { taskId.value = id }
  function setAnalysisResult(result) {
    analysisResult.value = result
    skinType.value = result?.skin_type || null
    analysisStatus.value = 'completed'
  }
  function setAnalysisStatus(status) { analysisStatus.value = status }
  function setAnalysisProgress(progress) { analysisProgress.value = progress }
  function addPhoto(photo) {
    if (uploadedPhotos.value.length < 5) {
      uploadedPhotos.value.push(photo)
    }
  }
  function removePhoto(index) {
    uploadedPhotos.value.splice(index, 1)
  }
  function reset() {
    taskId.value = null
    analysisResult.value = null
    skinType.value = null
    uploadedPhotos.value = []
    analysisStatus.value = 'idle'
    analysisProgress.value = 0
  }

  return {
    taskId, analysisResult, skinType, uploadedPhotos,
    analysisStatus, analysisProgress,
    hasResult, resultSkinType,
    setTaskId, setAnalysisResult, setAnalysisStatus, setAnalysisProgress,
    addPhoto, removePhoto, reset
  }
})

export const useSkinTypesStore = defineStore('skinTypes', () => {
  const types = ref([])
  const currentDetail = ref(null)
  const loading = ref(false)

  async function fetchTypes() {
    if (types.value.length > 0) return types.value
    loading.value = true
    try {
      const { getSkinTypes } = await import('../api/skin-types.js')
      const data = await getSkinTypes()
      types.value = data.types
      return data.types
    } finally {
      loading.value = false
    }
  }

  async function fetchDetail(typeId) {
    loading.value = true
    try {
      const { getSkinTypeDetail } = await import('../api/skin-types.js')
      const data = await getSkinTypeDetail(typeId)
      currentDetail.value = data
      return data
    } finally {
      loading.value = false
    }
  }

  return { types, currentDetail, loading, fetchTypes, fetchDetail }
})
