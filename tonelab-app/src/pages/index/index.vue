<template>
  <view class="page-container">
    <!-- Status bar spacer -->
    <view :style="{ height: statusBarHeight + 'px', background: 'transparent' }"></view>

    <!-- Top bar -->
    <view class="top-bar">
      <text class="top-bar-title">ToneLab</text>
    </view>

    <!-- Hero Banner -->
    <view class="hero-banner">
      <text class="hero-brand">ToneLab</text>
      <text class="hero-title">发现你的专属色彩密码</text>
      <text class="hero-subtitle">AI 智能肤色分析，定制美丽方案</text>
      <view class="hero-cta" @tap="goUpload">
        <text class="hero-cta-text">开始分析</text>
      </view>
      <text class="hero-trust">12,000+ 用户已完成分析</text>
    </view>

    <!-- Features Section -->
    <view class="section">
      <view class="section-title">核心功能</view>
      <view class="feature-card" v-for="item in features" :key="item.title">
        <view class="feature-icon" :style="{ backgroundColor: '#e8f2ff' }">
          <text :style="{ fontSize: '40rpx', color: '#007AFF' }">{{ item.icon }}</text>
        </view>
        <view class="feature-content">
          <text class="feature-title">{{ item.title }}</text>
          <text class="feature-desc">{{ item.desc }}</text>
        </view>
      </view>
    </view>

    <!-- Steps Section -->
    <view class="section">
      <view class="section-title">使用流程</view>
      <view class="steps-grid">
        <view class="step-card" v-for="(step, index) in steps" :key="step.title">
          <view class="step-number">
            <text class="step-number-text">{{ index + 1 }}</text>
          </view>
          <text class="step-title">{{ step.title }}</text>
          <text class="step-desc">{{ step.desc }}</text>
        </view>
      </view>
    </view>

    <!-- KFP-KCI Pie Chart Section -->
    <view class="section">
      <view class="section-title">KFP-KCI 韩式 12 分型</view>
      <text class="section-desc" style="margin: 0 32rpx 24rpx; font-size: 26rpx; color: #8e8e93; line-height: 1.5; padding-left: 22rpx;">点击色型了解详细特征与推荐</text>
      <PieChart :size="480" @select="goSkinTypeDetail" />
    </view>

    <!-- CTA Banner -->
    <view class="section">
      <view class="cta-banner">
        <text class="cta-banner-title">准备好发现适合你的色彩了吗？</text>
        <view class="cta-banner-btn" @tap="goUpload">
          <text class="cta-banner-btn-text">立即开始</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { ref, onMounted } from 'vue'
import PieChart from '../../components/PieChart.vue'

export default {
  components: { PieChart },
  setup() {
    const statusBarHeight = ref(44)

    const features = ref([
      { icon: '🔍', title: 'AI 智能分析', desc: '上传素颜照，深度学习精准识别肤色类型与色调' },
      { icon: '🎨', title: '个性化推荐', desc: '化妆品、衣物颜色、水晶配饰，量身定制' }
    ])

    const steps = ref([
      { title: '上传照片', desc: '3-5 张素颜照' },
      { title: 'AI 分析', desc: '深度肤色识别' },
      { title: '获取方案', desc: '个性化推荐' }
    ])

    onMounted(() => {
      const sysInfo = uni.getSystemInfoSync()
      statusBarHeight.value = sysInfo.statusBarHeight || 44
    })

    const goUpload = () => {
      uni.switchTab({ url: '/pages/upload/upload' })
    }

    const goSkinTypeDetail = (typeId) => {
      uni.navigateTo({ url: `/pages/skin-type-detail/skin-type-detail?typeId=${typeId}` })
    }

    return { statusBarHeight, features, steps, goUpload, goSkinTypeDetail }
  }
}
</script>

<style scoped>
.top-bar {
  position: sticky;
  top: 0;
  z-index: 30;
  height: 88rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1rpx solid #e5e5ea;
}

.top-bar-title {
  font-size: 34rpx;
  font-weight: 600;
  letter-spacing: -0.02em;
  color: #1d1d1f;
}

.hero-banner {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 64rpx 32rpx 80rpx;
  background: linear-gradient(180deg, #FDDCBD 0%, #E8D5F0 40%, #B8D4FF 100%);
  gap: 24rpx;
}

.hero-brand {
  font-size: 72rpx;
  font-weight: 700;
  letter-spacing: -0.03em;
  color: #1d1d1f;
  line-height: 1.1;
}

.hero-title {
  font-size: 44rpx;
  font-weight: 600;
  line-height: 1.2;
  color: #1d1d1f;
}

.hero-subtitle {
  font-size: 30rpx;
  line-height: 1.55;
  color: #48484a;
}

.hero-cta {
  margin-top: 16rpx;
  height: 96rpx;
  padding: 0 64rpx;
  border-radius: 999rpx;
  background: #007AFF;
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero-cta-text {
  color: #fff;
  font-size: 32rpx;
  font-weight: 600;
}

.hero-trust {
  margin-top: 16rpx;
  font-size: 24rpx;
  color: #6e6e73;
}

.section {
  padding: 48rpx 0 32rpx;
}

.feature-card {
  display: flex;
  align-items: flex-start;
  gap: 28rpx;
  margin: 0 32rpx 24rpx;
  padding: 32rpx;
  border: 1rpx solid #e5e5ea;
  border-radius: 19.2rpx;
  background: #fff;
  box-shadow: 0 2rpx 4rpx -1rpx rgba(0, 0, 0, 0.05);
}

.feature-icon {
  width: 88rpx;
  height: 88rpx;
  border-radius: 23rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.feature-content {
  flex: 1;
  min-width: 0;
}

.feature-title {
  display: block;
  font-size: 32rpx;
  font-weight: 600;
  color: #1d1d1f;
  margin-bottom: 8rpx;
}

.feature-desc {
  display: block;
  font-size: 28rpx;
  color: #8e8e93;
  line-height: 1.5;
}

.steps-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20rpx;
  padding: 0 32rpx;
}

.step-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 20rpx;
  padding: 32rpx 16rpx;
  border: 1rpx solid #e5e5ea;
  border-radius: 19.2rpx;
  background: #fff;
  box-shadow: 0 2rpx 4rpx -1rpx rgba(0, 0, 0, 0.05);
}

.step-number {
  width: 64rpx;
  height: 64rpx;
  border-radius: 999rpx;
  background: #007AFF;
  display: flex;
  align-items: center;
  justify-content: center;
}

.step-number-text {
  color: #fff;
  font-size: 28rpx;
  font-weight: 700;
}

.step-title {
  font-size: 30rpx;
  font-weight: 600;
  color: #1d1d1f;
}

.step-desc {
  font-size: 24rpx;
  color: #8e8e93;
}

.cta-banner {
  margin: 0 32rpx;
  padding: 56rpx 40rpx;
  border-radius: 19.2rpx;
  background: #007AFF;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 24rpx;
}

.cta-banner-title {
  color: #fff;
  font-size: 36rpx;
  font-weight: 600;
  text-align: center;
}

.cta-banner-btn {
  height: 96rpx;
  padding: 0 64rpx;
  border-radius: 999rpx;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
}

.cta-banner-btn-text {
  color: #007AFF;
  font-size: 30rpx;
  font-weight: 600;
}
</style>
