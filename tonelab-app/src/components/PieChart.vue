<template>
  <view class="pie-chart-wrapper">
    <view class="pie-container" :style="{ width: size + 'rpx', height: size + 'rpx' }">
      <!-- Donut ring -->
      <view class="pie-ring" :style="ringStyle">
        <!-- Clickable sector overlays -->
        <view
          v-for="(type, index) in typeList"
          :key="type.id"
          class="pie-sector"
          :style="{ transform: `rotate(${index * 30}deg)` }"
          @tap="onSectorTap(type.id)"
        >
          <text class="sector-label" :style="{ transform: `rotate(${-index * 30 - 15}deg)` }">
            {{ type.cn }}
          </text>
        </view>
      </view>
      <!-- Center circle -->
      <view class="pie-center">
        <text class="center-number">12</text>
        <text class="center-label">色型</text>
      </view>
    </view>

    <!-- Legend -->
    <view class="legend-grid">
      <view
        v-for="season in seasonRows"
        :key="season.label"
        class="legend-row"
      >
        <view
          v-for="type in season.types"
          :key="type.id"
          class="legend-item"
          @tap="onSectorTap(type.id)"
        >
          <view class="legend-dot" :style="{ backgroundColor: type.hex }"></view>
          <text class="legend-name">{{ type.cn }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { SKIN_TYPE_ORDER, SKIN_TYPE_COLORS, SEASONS } from '../utils/constants.js'

export default {
  name: 'PieChart',
  props: {
    size: { type: Number, default: 480 }
  },
  emits: ['select'],
  computed: {
    typeList() {
      return SKIN_TYPE_ORDER.map(id => ({ id, ...SKIN_TYPE_COLORS[id] }))
    },
    seasonRows() {
      return [
        { label: '春季', types: SEASONS.spring.types.map(id => ({ id, ...SKIN_TYPE_COLORS[id] })) },
        { label: '夏季', types: SEASONS.summer.types.map(id => ({ id, ...SKIN_TYPE_COLORS[id] })) },
        { label: '秋季', types: SEASONS.autumn.types.map(id => ({ id, ...SKIN_TYPE_COLORS[id] })) },
        { label: '冬季', types: SEASONS.winter.types.map(id => ({ id, ...SKIN_TYPE_COLORS[id] })) }
      ]
    },
    ringStyle() {
      const stops = this.typeList.map((type, i) =>
        `${type.hex} ${i * 30}deg ${(i + 1) * 30}deg`
      ).join(', ')
      return {
        background: `conic-gradient(${stops})`
      }
    }
  },
  methods: {
    onSectorTap(typeId) {
      this.$emit('select', typeId)
    }
  }
}
</script>

<style scoped>
.pie-chart-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.pie-container {
  position: relative;
  margin: 0 auto;
}

.pie-ring {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  border-radius: 50%;
}

.pie-sector {
  position: absolute;
  top: 0;
  left: 50%;
  width: 50%;
  height: 50%;
  transform-origin: 0% 100%;
}

.sector-label {
  position: absolute;
  top: 50%;
  left: 50%;
  font-size: 18rpx;
  font-weight: 500;
  color: #1d1d1f;
  white-space: nowrap;
  pointer-events: none;
  opacity: 0.7;
}

.pie-center {
  position: absolute;
  top: 20%;
  left: 20%;
  width: 60%;
  height: 60%;
  border-radius: 50%;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.center-number {
  font-size: 72rpx;
  font-weight: 700;
  color: #1d1d1f;
  line-height: 1;
}

.center-label {
  font-size: 26rpx;
  font-weight: 500;
  color: #8e8e93;
  margin-top: 4rpx;
}

.legend-grid {
  width: 100%;
  max-width: 560rpx;
  margin-top: 32rpx;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.legend-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16rpx;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 12rpx;
  padding: 8rpx 0;
}

.legend-dot {
  width: 24rpx;
  height: 24rpx;
  border-radius: 999rpx;
  flex-shrink: 0;
  border: 1rpx solid rgba(0, 0, 0, 0.08);
}

.legend-name {
  font-size: 26rpx;
  font-weight: 500;
  color: #3c3c43;
}
</style>
