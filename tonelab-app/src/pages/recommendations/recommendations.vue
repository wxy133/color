<template>
  <view class="page-container">
    <view :style="{ height: statusBarHeight + 'px' }"></view>
    <view class="top-bar">
      <text class="top-bar-title">个性推荐</text>
    </view>

    <!-- Empty state -->
    <view v-if="!recommendations" class="empty-state">
      <text class="empty-icon">💎</text>
      <text class="empty-title">暂无推荐</text>
      <text class="empty-desc">完成肤色分析后，这里会显示专属推荐</text>
      <view class="empty-btn" @tap="goUpload">
        <text class="empty-btn-text">去分析肤色</text>
      </view>
    </view>

    <template v-if="recommendations">
      <!-- Header -->
      <view class="rec-header">
        <text class="rec-header-title">个性推荐</text>
        <text class="rec-header-sub">基于你的{{ skinTypeName }}定制</text>
      </view>

      <!-- Cosmetics Section -->
      <view class="section">
        <view class="section-title">化妆品推荐</view>
        <view class="card" v-for="(item, i) in cosmetics" :key="i" style="border: none;">
          <text class="cosmetic-category">{{ item.category }}</text>
          <view class="cosmetic-swatches">
            <view
              v-for="(swatch, j) in item.color_swatches"
              :key="j"
              class="cosmetic-swatch-wrapper"
            >
              <view class="cosmetic-swatch" :style="{ backgroundColor: swatch.hex }"></view>
              <text class="cosmetic-swatch-name">{{ swatch.name }}</text>
            </view>
          </view>
          <text class="cosmetic-note">{{ item.note }}</text>
        </view>
      </view>

      <!-- Clothing Colors Section -->
      <view class="section">
        <view class="section-title">适合的衣物颜色</view>
        <view class="color-grid">
          <view class="color-card" v-for="(color, i) in clothingColors" :key="i">
            <view class="color-block" :style="{ backgroundColor: color.hex }"></view>
            <text class="color-name">{{ color.name }}</text>
          </view>
        </view>
        <view class="card" style="border: none; margin-top: 24rpx;">
          <text class="fabric-title">面料建议</text>
          <text class="fabric-text">{{ fabricAdvice }}</text>
        </view>
      </view>

      <!-- Crystal Accessories Section -->
      <view class="section">
        <view class="section-title">水晶配饰推荐</view>
        <scroll-view scroll-x class="crystal-scroll">
          <view class="crystal-card" v-for="(crystal, i) in crystals" :key="i">
            <view class="crystal-accent" :style="{ backgroundColor: crystal.accent_hex }"></view>
            <text class="crystal-name">{{ crystal.name }}</text>
            <text class="crystal-desc">{{ crystal.description }}</text>
          </view>
        </scroll-view>
      </view>

      <!-- Share -->
      <view class="share-card">
        <text class="share-text">分享你的肤色报告给好友</text>
        <view class="share-btn" @tap="handleShare">
          <text class="share-btn-text">分享</text>
        </view>
      </view>
    </template>
  </view>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useAnalysisStore } from '../../store/index.js'
import { getRecommendations } from '../../api/recommendations.js'

export default {
  setup() {
    const statusBarHeight = ref(44)
    const store = useAnalysisStore()
    const recommendations = ref(null)

    const skinTypeName = computed(() => {
      const typeMap = {
        warm_spring: '暖春型', bright_spring: '亮春型', soft_spring: '柔春型',
        bright_summer: '亮夏型', cool_summer: '冷夏型', soft_summer: '柔夏型',
        bright_autumn: '亮秋型', warm_autumn: '暖秋型', soft_autumn: '柔秋型',
        bright_winter: '亮冬型', cool_winter: '冷冬型', deep_winter: '深冬型'
      }
      return typeMap[store.skinType] || '肤色类型'
    })

    const cosmetics = computed(() => recommendations.value?.cosmetics || [])
    const clothingColors = computed(() => recommendations.value?.clothing?.recommended_colors || [])
    const fabricAdvice = computed(() => recommendations.value?.clothing?.fabric_advice || '')
    const crystals = computed(() => recommendations.value?.crystals || [])

    const goUpload = () => {
      uni.switchTab({ url: '/pages/upload/upload' })
    }

    const handleShare = () => {
      // #ifdef H5
      if (window.wx) {
        wx.updateAppMessageShareData({
          title: `我的肤色类型是${skinTypeName.value}，来测测你的吧！`,
          desc: 'ToneLab AI智能肤色分析',
          link: window.location.href,
          success: () => uni.showToast({ title: '分享成功', icon: 'success' })
        })
      } else {
        uni.setClipboardData({
          data: `ToneLab 肤色分析 - 我的肤色类型是${skinTypeName.value}`,
          success: () => uni.showToast({ title: '链接已复制', icon: 'success' })
        })
      }
      // #endif
      // #ifdef MP-WEIXIN
      // Use uni.share or wx.miniProgram.shareMessageToFriend
      // #endif
    }

    onMounted(async () => {
      try {
        const sysInfo = uni.getSystemInfoSync()
        statusBarHeight.value = sysInfo.statusBarHeight || 44
      } catch (e) {}

      if (store.skinType && !recommendations.value) {
        try {
          const data = await getRecommendations(store.skinType)
          recommendations.value = data
        } catch (e) {
          // Use fallback mock data
          recommendations.value = {
            cosmetics: [
              { category: '粉底液', color_swatches: [{ name: '暖调自然色', hex: '#D4A574' }, { name: '暖杏色', hex: '#E8C4A0' }], note: '推荐品牌色号参考' },
              { category: '口红', color_swatches: [{ name: '珊瑚色', hex: '#FF6B6B' }, { name: '砖红色', hex: '#E07A5F' }], note: '珊瑚色、砖红色系最适合你的暖调肤色' },
              { category: '眼影', color_swatches: [{ name: '金色', hex: '#DAA520' }, { name: '暖棕', hex: '#8B6914' }, { name: '蜜桃', hex: '#FDDCBD' }], note: '金色、暖棕、蜜桃色系' }
            ],
            clothing: {
              recommended_colors: [
                { name: '珊瑚粉', hex: '#FF6B6B' }, { name: '暖杏色', hex: '#F4A460' },
                { name: '橄榄绿', hex: '#6B8E6B' }, { name: '奶油白', hex: '#FFFDD0' },
                { name: '金棕色', hex: '#8B6914' }, { name: '赭石色', hex: '#CD853F' }
              ],
              fabric_advice: '丝绸、天鹅绒、亚麻等天然面料最适合暖调肤色，避免大面积冷色调反光面料'
            },
            crystals: [
              { name: '黄水晶', description: '增强自信，吸引正能量', accent_hex: '#DAA520' },
              { name: '红玛瑙', description: '促进血液循环，增添气色', accent_hex: '#C0392B' },
              { name: '琥珀', description: '温暖守护，缓解焦虑', accent_hex: '#FFBF00' }
            ]
          }
        }
      }
    })

    return {
      statusBarHeight, recommendations, skinTypeName,
      cosmetics, clothingColors, fabricAdvice, crystals,
      goUpload, handleShare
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

.empty-btn-text { color: #fff; font-size: 30rpx; font-weight: 600; }

.rec-header {
  padding: 32rpx;
  text-align: center;
}

.rec-header-title {
  display: block;
  font-size: 40rpx;
  font-weight: 600;
  color: #1d1d1f;
}

.rec-header-sub {
  display: block;
  font-size: 28rpx;
  color: #8e8e93;
  margin-top: 8rpx;
}

.section { padding: 16rpx 0 32rpx; }

.card {
  margin: 0 32rpx 24rpx;
  padding: 32rpx;
  border: 1rpx solid #e5e5ea;
  border-radius: 19.2rpx;
  background: #fff;
  box-shadow: 0 2rpx 4rpx -1rpx rgba(0, 0, 0, 0.05);
}

.cosmetic-category {
  display: block;
  font-size: 32rpx;
  font-weight: 600;
  color: #1d1d1f;
  margin-bottom: 20rpx;
}

.cosmetic-swatches {
  display: flex;
  gap: 24rpx;
  margin-bottom: 16rpx;
}

.cosmetic-swatch-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}

.cosmetic-swatch {
  width: 72rpx;
  height: 72rpx;
  border-radius: 16rpx;
  border: 1rpx solid rgba(0, 0, 0, 0.06);
}

.cosmetic-swatch-name {
  font-size: 22rpx;
  color: #6e6e73;
}

.cosmetic-note {
  display: block;
  font-size: 26rpx;
  color: #8e8e93;
  margin-top: 16rpx;
  line-height: 1.5;
}

.color-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20rpx;
  padding: 0 32rpx;
}

.color-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
}

.color-block {
  width: 100%;
  aspect-ratio: 1;
  border-radius: 16rpx;
  border: 1rpx solid rgba(0, 0, 0, 0.06);
}

.color-name {
  font-size: 24rpx;
  color: #3c3c43;
}

.fabric-title {
  display: block;
  font-size: 28rpx;
  font-weight: 600;
  color: #1d1d1f;
  margin-bottom: 12rpx;
}

.fabric-text {
  display: block;
  font-size: 26rpx;
  color: #48484a;
  line-height: 1.6;
}

.crystal-scroll {
  white-space: nowrap;
  padding: 0 32rpx;
}

.crystal-card {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
  width: 240rpx;
  padding: 32rpx 24rpx;
  margin-right: 20rpx;
  border: 1rpx solid #e5e5ea;
  border-radius: 19.2rpx;
  background: #fff;
  vertical-align: top;
  white-space: normal;
}

.crystal-accent {
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
  border: 1rpx solid rgba(0, 0, 0, 0.06);
}

.crystal-name {
  font-size: 28rpx;
  font-weight: 600;
  color: #1d1d1f;
}

.crystal-desc {
  font-size: 22rpx;
  color: #8e8e93;
  text-align: center;
  line-height: 1.4;
}

.share-card {
  margin: 32rpx;
  padding: 48rpx 32rpx;
  border: 4rpx dashed #e5e5ea;
  border-radius: 19.2rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 24rpx;
}

.share-text {
  font-size: 28rpx;
  color: #6e6e73;
}

.share-btn {
  height: 72rpx;
  padding: 0 48rpx;
  border-radius: 999rpx;
  background: #007AFF;
  display: flex;
  align-items: center;
  justify-content: center;
}

.share-btn-text { color: #fff; font-size: 28rpx; font-weight: 600; }
</style>
