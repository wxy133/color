<template>
  <view class="page-container">
    <view :style="{ height: statusBarHeight + 'px' }"></view>

    <!-- Top bar with back -->
    <view class="top-bar">
      <view class="top-bar-back" @tap="goBack">
        <text class="back-arrow">←</text>
      </view>
      <text class="top-bar-title">色型详情</text>
      <view style="width: 60rpx;"></view>
    </view>

    <template v-if="detail">
      <!-- Type Header -->
      <view class="type-header">
        <text class="type-name-cn">{{ detail.name_cn }}</text>
        <text class="type-name-en">{{ detail.name_en }}</text>
        <text class="type-name-kr">{{ detail.name_kr }}</text>
        <view class="type-badge">
          <text class="type-badge-text">KFP {{ detail.kfp_code }}</text>
        </view>
      </view>

      <!-- Overview -->
      <view class="section">
        <view class="section-title">类型概述</view>
        <view class="card" style="border: none;">
          <text class="overview-text">{{ detail.overview }}</text>
        </view>
      </view>

      <!-- Key Characteristics -->
      <view class="section">
        <view class="section-title">核心特征</view>
        <view class="metrics-grid">
          <MetricCard
            v-for="(metric, i) in characteristics"
            :key="metric.label"
            :label="metric.label"
            :value="metric.value"
            :indicatorColor="metric.color"
          />
        </view>
      </view>

      <!-- Color Palette -->
      <view class="section">
        <view class="section-title">推荐色板</view>
        <scroll-view scroll-x class="palette-scroll">
          <view class="palette-list">
            <view
              v-for="(color, i) in detail.recommended_colors"
              :key="i"
              class="palette-item"
            >
              <ColorSwatch :color="color.hex" :name="color.name" />
            </view>
          </view>
        </scroll-view>
      </view>

      <!-- Avoid Colors -->
      <view class="section">
        <view class="section-title">避免色系</view>
        <view class="avoid-grid">
          <ColorSwatch
            v-for="(color, i) in detail.avoid_colors"
            :key="i"
            :color="color.hex"
            :name="color.name"
            :avoid="true"
          />
        </view>
      </view>

      <!-- Makeup Tips -->
      <view class="section">
        <view class="section-title">妆容建议</view>
        <view class="card" v-for="(tip, i) in detail.makeup_tips" :key="i" style="border: none;">
          <text class="tip-category">{{ tip.category }}</text>
          <text class="tip-text">{{ tip.tip }}</text>
        </view>
      </view>

      <!-- CTA -->
      <view class="btn-primary" @tap="goUpload" style="margin-top: 16rpx; margin-bottom: 32rpx;">
        <text style="color: #fff; font-size: 30rpx; font-weight: 600;">上传照片，测测你是哪种色型</text>
      </view>
    </template>

    <!-- Loading -->
    <view v-if="!detail && !error" class="loading-state">
      <text class="loading-text">加载中...</text>
    </view>

    <!-- Error -->
    <view v-if="error" class="empty-state">
      <text class="empty-title">加载失败</text>
      <text class="empty-desc">{{ error }}</text>
    </view>
  </view>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useSkinTypesStore } from '../../store/index.js'
import { SKIN_TYPE_COLORS } from '../../utils/constants.js'
import MetricCard from '../../components/MetricCard.vue'
import ColorSwatch from '../../components/ColorSwatch.vue'

export default {
  components: { MetricCard, ColorSwatch },
  setup() {
    const statusBarHeight = ref(44)
    const detail = ref(null)
    const error = ref(null)
    const skinTypesStore = useSkinTypesStore()

    const characteristics = ref([
      { label: '色温', value: '暖调 Warm', color: '#FF9500' },
      { label: '明度', value: '高 Bright', color: '#FFD700' },
      { label: '饱和度', value: '中高 Medium-High', color: '#007AFF' },
      { label: '季节', value: '春季 Spring', color: '#34C759' }
    ])

    const goBack = () => {
      uni.navigateBack()
    }

    const goUpload = () => {
      uni.switchTab({ url: '/pages/upload/upload' })
    }

    onMounted(async () => {
      try {
        const sysInfo = uni.getSystemInfoSync()
        statusBarHeight.value = sysInfo.statusBarHeight || 44
      } catch (e) {}

      // Get typeId from route query
      const pages = getCurrentPages()
      const currentPage = pages[pages.length - 1]
      const typeId = currentPage.$page?.options?.typeId || currentPage.$route?.query?.typeId || 'warm_spring'

      try {
        const data = await skinTypesStore.fetchDetail(typeId)
        if (data) {
          detail.value = data
          // Update characteristics from API data
          if (data.characteristics) {
            const charColorMap = { warm: '#FF9500', cool: '#007AFF', spring: '#34C759', summer: '#5856D6', autumn: '#FF9500', winter: '#5E5CE6' }
            characteristics.value = [
              { label: '色温', value: data.characteristics.temperature?.label || '暖调 Warm', color: charColorMap[data.characteristics.temperature?.level] || '#FF9500' },
              { label: '明度', value: data.characteristics.brightness?.label || '高 Bright', color: '#FFD700' },
              { label: '饱和度', value: data.characteristics.saturation?.label || '中高 Medium-High', color: '#007AFF' },
              { label: '季节', value: data.characteristics.season?.label || '春季 Spring', color: charColorMap[data.characteristics.season?.level] || '#34C759' }
            ]
          }
        }
      } catch (err) {
        // Use fallback mock data for warm_spring
        const typeInfo = SKIN_TYPE_COLORS[typeId]
        detail.value = {
          id: typeId,
          name_cn: typeInfo?.cn || '暖春型',
          name_en: typeInfo?.en || 'Warm Spring',
          name_kr: typeInfo?.kr || '봄 웜',
          kfp_code: '2L',
          overview: '暖春型肤色底色偏黄暖，肤色明亮清透，带有自然的金色光泽。适合温暖、明亮的色彩，搭配金色调饰品尤为出众。在韩国个人色彩分析体系中，暖春型是最具活力和亲和力的色型之一。',
          recommended_colors: [
            { name: '珊瑚色', hex: '#FF6B6B' },
            { name: '杏色', hex: '#F4A460' },
            { name: '暖黄', hex: '#FFD700' },
            { name: '金棕', hex: '#8B6914' },
            { name: '橄榄绿', hex: '#6B8E6B' },
            { name: '奶油白', hex: '#FFFDD0' },
            { name: '赭石', hex: '#CD853F' },
            { name: '蜜桃色', hex: '#FDDCBD' }
          ],
          avoid_colors: [
            { name: '冰粉', hex: '#FFB6C1' },
            { name: '薰衣草紫', hex: '#E6E6FA' },
            { name: '冷灰蓝', hex: '#7B9EA8' },
            { name: '银白', hex: '#E8E8E8' }
          ],
          makeup_tips: [
            { category: '粉底', tip: '选择暖调自然色 / 暖杏色系粉底，避免冷调粉底' },
            { category: '口红', tip: '珊瑚色、砖红色、暖橘色系最衬肤色' },
            { category: '眼影', tip: '金色、暖棕、蜜桃色系，增添温暖光泽' }
          ]
        }
      }
    })

    return { statusBarHeight, detail, error, characteristics, goBack, goUpload }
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

.top-bar-back { width: 60rpx; }
.back-arrow { font-size: 36rpx; color: #007AFF; }
.top-bar-title { font-size: 34rpx; font-weight: 600; color: #1d1d1f; }

.type-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 64rpx 32rpx 48rpx;
  background: linear-gradient(135deg, #FDDCBD 0%, #B8D4FF 100%);
  gap: 8rpx;
}

.type-name-cn {
  font-size: 56rpx;
  font-weight: 700;
  color: #1d1d1f;
}

.type-name-en {
  font-size: 30rpx;
  color: #48484a;
}

.type-name-kr {
  font-size: 26rpx;
  color: #6e6e73;
}

.type-badge {
  margin-top: 16rpx;
  height: 52rpx;
  padding: 0 28rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.6);
  display: flex;
  align-items: center;
}

.type-badge-text {
  font-size: 24rpx;
  font-weight: 600;
  color: #1d1d1f;
}

.section { padding: 32rpx 0; }

.card {
  margin: 0 32rpx 24rpx;
  padding: 32rpx;
  border: 1rpx solid #e5e5ea;
  border-radius: 19.2rpx;
  background: #fff;
  box-shadow: 0 2rpx 4rpx -1rpx rgba(0, 0, 0, 0.05);
}

.overview-text {
  font-size: 28rpx;
  color: #48484a;
  line-height: 1.7;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20rpx;
  padding: 0 32rpx;
}

.palette-scroll {
  white-space: nowrap;
  padding: 0 32rpx;
}

.palette-list {
  display: inline-flex;
  gap: 24rpx;
}

.palette-item {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
}

.avoid-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 24rpx;
  padding: 0 32rpx;
  justify-content: center;
}

.tip-category {
  display: block;
  font-size: 30rpx;
  font-weight: 600;
  color: #1d1d1f;
  margin-bottom: 12rpx;
}

.tip-text {
  display: block;
  font-size: 28rpx;
  color: #48484a;
  line-height: 1.5;
}

.loading-state {
  display: flex;
  align-items: center;
  justify-content: center;
  padding-top: 200rpx;
}

.loading-text { font-size: 28rpx; color: #8e8e93; }
</style>
