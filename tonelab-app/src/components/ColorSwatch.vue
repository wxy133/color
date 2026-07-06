<template>
  <view class="color-swatch" @tap="$emit('tap')">
    <view class="swatch-circle" :style="{ backgroundColor: color }">
      <text v-if="avoid" class="avoid-x">✕</text>
    </view>
    <text class="swatch-name">{{ name }}</text>
  </view>
</template>

<script>
export default {
  name: 'ColorSwatch',
  props: {
    color: { type: String, required: true },
    name: { type: String, default: '' },
    avoid: { type: Boolean, default: false },
    size: { type: Number, default: 80 }
  },
  emits: ['tap']
}
</script>

<style scoped>
.color-swatch {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}

.swatch-circle {
  width: 80rpx;
  height: 80rpx;
  border-radius: 16rpx;
  border: 1rpx solid rgba(0, 0, 0, 0.06);
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avoid-x {
  font-size: 36rpx;
  color: rgba(255, 255, 255, 0.9);
  font-weight: 700;
  text-shadow: 0 1rpx 2rpx rgba(0, 0, 0, 0.3);
}

.swatch-name {
  font-size: 22rpx;
  color: #6e6e73;
  text-align: center;
}
</style>
