<template>
  <view class="page-container">
    <!-- Status bar spacer -->
    <view :style="{ height: statusBarHeight + 'px', background: 'transparent' }"></view>

    <!-- Top bar with back -->
    <view class="top-bar">
      <view class="top-bar-back" @tap="goBack">
        <text class="back-arrow">←</text>
      </view>
      <text class="top-bar-title">上传素颜照片</text>
      <view style="width: 60rpx;"></view>
    </view>

    <!-- Guidelines Card -->
    <view class="card" style="margin-top: 24rpx; background: #f2f2f7; border: none;">
      <text class="guidelines-title">拍摄指南</text>
      <view class="guideline-item" v-for="(item, i) in guidelines" :key="i">
        <text :class="item.valid ? 'check-yes' : 'check-no'">{{ item.valid ? '✓' : '✗' }}</text>
        <text class="guideline-text">{{ item.text }}</text>
      </view>
    </view>

    <!-- Upload Zone -->
    <view class="upload-zone" @tap="choosePhoto">
      <text class="upload-icon">📷</text>
      <text class="upload-main-text">点击拍照或从相册选择</text>
      <text class="upload-sub-text">支持 JPG、PNG，单张 ≤10MB</text>
      <view class="upload-btn" @tap.stop="choosePhoto">
        <text class="upload-btn-text">选择照片</text>
      </view>
    </view>

    <!-- Photo Slots -->
    <view class="photo-grid">
      <view
        v-for="(photo, index) in photoSlots"
        :key="index"
        class="photo-slot"
        :class="{ 'photo-filled': photo.uri, 'photo-empty': !photo.uri }"
        @tap="photo.uri ? previewPhoto(index) : choosePhoto()"
      >
        <image v-if="photo.uri" :src="photo.uri" mode="aspectFill" class="photo-image"></image>
        <view v-if="photo.uri" class="photo-check">
          <text class="check-icon">✓</text>
        </view>
        <text v-if="!photo.uri" class="photo-plus">+</text>
        <text class="slot-number">{{ index + 1 }}</text>
      </view>
    </view>

    <!-- Upload Status -->
    <view class="upload-status">
      <text class="status-text">已上传 {{ uploadedCount }}/5 张</text>
      <text v-if="uploadedCount >= 3" class="status-success">照片质量良好，可以开始分析</text>
    </view>

    <!-- CTA Button -->
    <view
      class="analyze-btn"
      :class="{ 'btn-disabled': uploadedCount < 3 || analyzing }"
      @tap="startAnalysis"
    >
      <text class="analyze-btn-text">
        {{ analyzing ? '分析中...' : '开始 AI 分析' }}
      </text>
    </view>
    <text class="analyze-note">预计分析时间：约 30 秒</text>
  </view>
</template>

<script>
import { ref, computed } from 'vue'
import { useAnalysisStore } from '../../store/index.js'
import { uploadPhotos, startAnalysis as apiStartAnalysis, pollAnalysisResult } from '../../api/analysis.js'

export default {
  setup() {
    const statusBarHeight = ref(44)
    const analyzing = ref(false)
    const store = useAnalysisStore()

    const guidelines = ref([
      { text: '自然光环境下拍摄', valid: true },
      { text: '正面平视，表情自然', valid: true },
      { text: '素颜状态，无妆容遮挡', valid: true },
      { text: '光线均匀，避免阴影', valid: true }
    ])

    // 5 photo slots
    const photoSlots = ref(Array.from({ length: 5 }, () => ({ uri: '' })))

    const uploadedCount = computed(() => photoSlots.value.filter(p => p.uri).length)

    const choosePhoto = () => {
      const remaining = 5 - uploadedCount.value
      if (remaining <= 0) {
        uni.showToast({ title: '最多上传 5 张照片', icon: 'none' })
        return
      }
      uni.chooseImage({
        count: remaining,
        sizeType: ['compressed'],
        sourceType: ['album', 'camera'],
        success: (res) => {
          const tempPaths = res.tempFilePaths
          let slotIndex = 0
          for (const path of tempPaths) {
            while (slotIndex < 5 && photoSlots.value[slotIndex].uri) {
              slotIndex++
            }
            if (slotIndex < 5) {
              photoSlots.value[slotIndex].uri = path
              store.addPhoto(path)
            }
            slotIndex++
          }
        }
      })
    }

    const previewPhoto = (index) => {
      uni.previewImage({
        urls: photoSlots.value.filter(p => p.uri).map(p => p.uri),
        current: photoSlots.value[index].uri
      })
    }

    const goBack = () => {
      uni.navigateBack()
    }

    const startAnalysis = async () => {
      if (uploadedCount.value < 3 || analyzing.value) return
      analyzing.value = true
      try {
        const selectedPhotos = photoSlots.value.filter(photo => photo.uri).map(photo => photo.uri)
        const uploadResult = await uploadPhotos(selectedPhotos)
        store.setTaskId(uploadResult.task_id)

        // Start analysis
        await apiStartAnalysis(uploadResult.task_id)

        // Poll for result
        const result = await pollAnalysisResult(
          uploadResult.task_id,
          (progress) => {
            store.setAnalysisProgress(progress)
          }
        )
        store.setAnalysisResult(result)

        // Navigate to report
        uni.switchTab({ url: '/pages/report/report' })
      } catch (err) {
        uni.showToast({ title: '分析失败，请重试', icon: 'none' })
      } finally {
        analyzing.value = false
      }
    }

    // Get status bar height
    try {
      const sysInfo = uni.getSystemInfoSync()
      statusBarHeight.value = sysInfo.statusBarHeight || 44
    } catch (e) {}

    return {
      statusBarHeight, guidelines, photoSlots, uploadedCount,
      analyzing, choosePhoto, previewPhoto, goBack, startAnalysis
    }
  }
}
</script>

<style scoped>
.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 32rpx;
  height: 88rpx;
  border-bottom: 1rpx solid #e5e5ea;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(12px);
}

.top-bar-back {
  width: 60rpx;
}

.back-arrow {
  font-size: 36rpx;
  color: #007AFF;
}

.top-bar-title {
  font-size: 34rpx;
  font-weight: 600;
  color: #1d1d1f;
}

.card {
  margin: 24rpx 32rpx;
  padding: 32rpx;
  border: 1rpx solid #e5e5ea;
  border-radius: 19.2rpx;
  background: #fff;
  box-shadow: 0 2rpx 4rpx -1rpx rgba(0, 0, 0, 0.05);
}

.guidelines-title {
  display: block;
  font-size: 32rpx;
  font-weight: 600;
  color: #1d1d1f;
  margin-bottom: 24rpx;
}

.guideline-item {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-bottom: 16rpx;
}

.guideline-item:last-child { margin-bottom: 0; }

.check-yes {
  font-size: 28rpx;
  color: #34C759;
  font-weight: 700;
}

.check-no {
  font-size: 28rpx;
  color: #FF3B30;
  font-weight: 700;
}

.guideline-text {
  font-size: 28rpx;
  color: #3c3c43;
  line-height: 1.5;
}

.upload-zone {
  margin: 32rpx;
  padding: 64rpx 32rpx;
  border: 4rpx dashed #e5e5ea;
  border-radius: 19.2rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16rpx;
}

.upload-icon { font-size: 64rpx; }
.upload-main-text { font-size: 30rpx; color: #3c3c43; font-weight: 500; }
.upload-sub-text { font-size: 24rpx; color: #8e8e93; }

.upload-btn {
  margin-top: 16rpx;
  height: 72rpx;
  padding: 0 48rpx;
  border-radius: 999rpx;
  background: #f2f2f7;
  display: flex;
  align-items: center;
  justify-content: center;
}

.upload-btn-text {
  font-size: 28rpx;
  font-weight: 600;
  color: #3c3c43;
}

.photo-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20rpx;
  padding: 0 32rpx;
  margin-top: 32rpx;
}

.photo-slot {
  aspect-ratio: 1;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

.photo-empty {
  border: 4rpx dashed #e5e5ea;
  background: #fafafa;
}

.photo-filled {
  border: 1rpx solid #e5e5ea;
}

.photo-image {
  width: 100%;
  height: 100%;
}

.photo-check {
  position: absolute;
  top: 8rpx;
  right: 8rpx;
  width: 40rpx;
  height: 40rpx;
  border-radius: 999rpx;
  background: #34C759;
  display: flex;
  align-items: center;
  justify-content: center;
}

.check-icon {
  color: #fff;
  font-size: 24rpx;
  font-weight: 700;
}

.photo-plus {
  font-size: 56rpx;
  color: #c7c7cc;
}

.slot-number {
  position: absolute;
  bottom: 8rpx;
  right: 8rpx;
  font-size: 20rpx;
  color: rgba(255, 255, 255, 0.8);
  background: rgba(0, 0, 0, 0.3);
  width: 36rpx;
  height: 36rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  line-height: 36rpx;
}

.upload-status {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
  margin-top: 24rpx;
}

.status-text {
  font-size: 26rpx;
  color: #6e6e73;
}

.status-success {
  font-size: 26rpx;
  color: #34C759;
}

.analyze-btn {
  margin: 32rpx 32rpx 16rpx;
  height: 96rpx;
  border-radius: 999rpx;
  background: #007AFF;
  display: flex;
  align-items: center;
  justify-content: center;
}

.analyze-btn.btn-disabled {
  opacity: 0.4;
}

.analyze-btn-text {
  color: #fff;
  font-size: 32rpx;
  font-weight: 600;
}

.analyze-note {
  display: block;
  text-align: center;
  font-size: 24rpx;
  color: #8e8e93;
  margin-bottom: 32rpx;
}
</style>
