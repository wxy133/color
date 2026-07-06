<template>
  <view class="metric-card">
    <view class="metric-indicator" :style="{ backgroundColor: indicatorColor }"></view>
    <view class="metric-content">
      <text class="metric-label">{{ label }}</text>
      <text class="metric-value">{{ value }}</text>
    </view>
  </view>
</template>

<script>
export default {
  name: 'MetricCard',
  props: {
    label: { type: String, required: true },
    value: { type: String, required: true },
    indicatorColor: { type: String, default: '#007AFF' }
  }
}
</script>

<style scoped>
.metric-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 16rpx;
  border: 1rpx solid #e5e5ea;
  border-radius: 19.2rpx;
  background: #ffffff;
}

.metric-indicator {
  width: 16rpx;
  height: 16rpx;
  border-radius: 999rpx;
}

.metric-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
}

.metric-label {
  font-size: 24rpx;
  color: #8e8e93;
}

.metric-value {
  font-size: 28rpx;
  font-weight: 600;
  color: #1d1d1f;
  font-family: 'DM Sans', monospace;
}
</style>
