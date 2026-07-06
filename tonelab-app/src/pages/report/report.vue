<template>
  <view class="page-container">
    <!-- Status bar spacer -->
    <view :style="{ height: statusBarHeight + 'px' }"></view>
    <view class="top-bar">
      <text class="top-bar-title">分析报告</text>
    </view>

    <!-- Empty state when no result -->
    <view v-if="!result" class="empty-state">
      <text class="empty-icon">📊</text>
      <text class="empty-title">暂无分析结果</text>
      <text class="empty-desc">上传 3-5 张素颜照片，开始你的肤色分析</text>
      <view class="empty-btn" @tap="goUpload">
        <text class="empty-btn-text">去上传照片</text>
      </view>
    </view>

    <!-- Result content -->
    <template v-if="result">
      <!-- Result Header -->
      <view class="result-header">
        <text class="result-badge">{{ result.type_name_cn || '暖色调 · 春季型' }}</text>
        <text class="result-confidence">分析置信度 {{ Math.round((result.confidence || 0.96) * 100) }}%</text>
        <text class="result-summary">{{ result.summary || '你的肤色偏向暖调，适合温暖明亮的色彩' }}</text>
      </view>

      <!-- Metrics Row -->
      <view class="metrics-grid">
        <MetricCard
          v-for="metric in metrics"
          :key="metric.label"
          :label="metric.label"
          :value="metric.value"
          :indicatorColor="metric.color"
        />
      </view>

      <!-- Undertone Analysis -->
      <view class="section">
        <view class="section-title">色调分析</view>
        <view class="card" style="border: none;">
          <!-- Spectrum bar -->
          <view class="spectrum-bar">
            <view class="spectrum-marker" :style="{ left: (result.undertone_analysis?.position || 0.3) * 100 + '%' }">
              <view class="marker-triangle"></view>
            </view>
          </view>
          <view class="undertone-columns">
            <view class="undertone-col">
              <text class="undertone-col-title">暖色调特征</text>
              <text class="undertone-item" v-for="(trait, i) in warmTraits" :key="i">• {{ trait }}</text>
            </view>
            <view class="undertone-col">
              <text class="undertone-col-title">推荐色调</text>
              <view class="tone-swatches">
                <view
                  v-for="(tone, i) in recommendedTones"
                  :key="i"
                  class="tone-swatch"
                  :style="{ backgroundColor: tone.hex }"
                ></view>
              </view>
              <view class="tone-labels">
                <text class="tone-label" v-for="(tone, i) in recommendedTones" :key="i">{{ tone.name }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- Skin Details -->
      <view class="section">
        <view class="section-title">肌肤特征</view>
        <view class="card" style="border: none;">
          <view class="detail-row" v-for="(item, i) in skinDetails" :key="i">
            <text class="detail-label">{{ item.label }}</text>
            <text class="detail-value">{{ item.value }}</text>
          </view>
        </view>
      </view>

      <!-- CTA -->
      <view class="btn-primary" @tap="goRecommendations" style="margin-top: 16rpx;">
        <text style="color: #fff; font-size: 30rpx; font-weight: 600;">查看个性推荐</text>
      </view>
    </template>
  </view>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useAnalysisStore } from '../../store/index.js'
import MetricCard from '../../components/MetricCard.vue'

export default {
  components: { MetricCard },
  setup() {
    const statusBarHeight = ref(44)
    const store = useAnalysisStore()
    const result = ref(store.analysisResult)

    const metrics = computed(() => {
      const r = result.value
      return [
        { label: '明度', value: r?.metrics?.brightness?.label || '中等', color: '#FFD700' },
        { label: '色温', value: r?.metrics?.temperature?.label || '暖调', color: '#FF9500' },
        { label: '饱和度', value: r?.metrics?.saturation?.label || '中高', color: '#007AFF' }
      ]
    })

    const warmTraits = computed(() => {
      return result.value?.undertone_analysis?.warm_traits || [
        '肤底带黄/金色',
        '金色首饰更衬肤色',
        '适合暖色系妆容'
      ]
    })

    const recommendedTones = computed(() => {
      return result.value?.undertone_analysis?.recommended_tones || [
        { name: '珊瑚色', hex: '#FF6B6B' },
        { name: '砖红色', hex: '#E07A5F' },
        { name: '暖杏色', hex: '#F4A460' },
        { name: '橄榄绿', hex: '#6B8E6B' },
        { name: '奶油白', hex: '#FFFDD0' },
        { name: '金棕色', hex: '#DAA520' }
      ]
    })

    const skinDetails = computed(() => {
      const r = result.value
      return [
        { label: '肤色类型', value: r?.skin_details?.skin_type || '暖春型 (Warm Spring)' },
        { label: '色调倾向', value: r?.skin_details?.undertone || '黄暖调 (Yellow-Warm)' },
        { label: '明度等级', value: r?.skin_details?.brightness_level || '中等 (Medium)' },
        { label: '推荐粉底', value: r?.skin_details?.foundation_recommendation || '暖调自然色系' }
      ]
    })

    const goUpload = () => {
      uni.switchTab({ url: '/pages/upload/upload' })
    }

    const goRecommendations = () => {
      uni.switchTab({ url: '/pages/recommendations/recommendations' })
    }

    onMounted(() => {
      try {
        const sysInfo = uni.getSystemInfoSync()
        statusBarHeight.value = sysInfo.statusBarHeight || 44
      } catch (e) {}
      // If no cached result, try to fetch
      if (!result.value && store.taskId) {
        // Could refetch here
      }
    })

    return {
      statusBarHeight, result, metrics, warmTraits,
      recommendedTones, skinDetails, goUpload, goRecommendations
    }
  }
}
</script>

<style scoped>
.top-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 88rpx;
  border-bottom: 1rpx solid #e5e5ea;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(12px);
}

.top-bar-title {
  font-size: 34rpx;
  font-weight: 600;
  color: #1d1d1f;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-top: 200rpx;
  gap: 16rpx;
}

.empty-icon { font-size: 96rpx; }
.empty-title { font-size: 36rpx; font-weight: 600; color: #1d1d1f; }
.empty-desc { font-size: 28rpx; color: #8e8e93; text-align: center; padding: 0 64rpx; }

.empty-btn {
  margin-top: 32rpx;
  height: 88rpx;
  padding: 0 64rpx;
  border-radius: 999rpx;
  background: #007AFF;
  display: flex;
  align-items: center;
  justify-content: center;
}

.empty-btn-text {
  color: #fff;
  font-size: 30rpx;
  font-weight: 600;
}

.result-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 64rpx 32rpx 48rpx;
  background: linear-gradient(135deg, #FDDCBD 0%, #B8D4FF 100%);
  gap: 12rpx;
}

.result-badge {
  font-size: 48rpx;
  font-weight: 700;
  color: #1d1d1f;
}

.result-confidence {
  font-size: 26rpx;
  color: #6e6e73;
}

.result-summary {
  font-size: 28rpx;
  color: #48484a;
  margin-top: 8rpx;
  line-height: 1.5;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20rpx;
  padding: 32rpx;
  margin: -16rpx 32rpx 32rpx;
  position: relative;
  z-index: 1;
}

.section {
  padding: 16rpx 0 32rpx;
}

.spectrum-bar {
  width: 100%;
  height: 32rpx;
  border-radius: 999rpx;
  background: linear-gradient(to right, #FFB347, #FFDAB9, #E8D5B7, #D4C5A9, #B8D4FF, #A8C8E8);
  position: relative;
  margin-bottom: 32rpx;
}

.spectrum-marker {
  position: absolute;
  top: -16rpx;
  transform: translateX(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
}

.marker-triangle {
  width: 0;
  height: 0;
  border-left: 12rpx solid transparent;
  border-right: 12rpx solid transparent;
  border-top: 16rpx solid #1d1d1f;
}

.undertone-columns {
  display: flex;
  gap: 32rpx;
}

.undertone-col {
  flex: 1;
}

.undertone-col-title {
  display: block;
  font-size: 28rpx;
  font-weight: 600;
  color: #1d1d1f;
  margin-bottom: 16rpx;
}

.undertone-item {
  display: block;
  font-size: 26rpx;
  color: #48484a;
  line-height: 1.8;
}

.tone-swatches {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  margin-bottom: 16rpx;
}

.tone-swatch {
  width: 48rpx;
  height: 48rpx;
  border-radius: 12rpx;
  border: 1rpx solid rgba(0, 0, 0, 0.06);
}

.tone-labels {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.tone-label {
  font-size: 22rpx;
  color: #6e6e73;
  width: 80rpx;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20rpx 0;
  border-bottom: 1rpx solid #f2f2f7;
}

.detail-row:last-child { border-bottom: none; }

.detail-label {
  font-size: 28rpx;
  color: #6e6e73;
}

.detail-value {
  font-size: 28rpx;
  font-weight: 500;
  color: #1d1d1f;
}
</style>
