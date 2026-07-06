<script>
export default {
  onLaunch() {
    console.log('ToneLab App Launch')
  },
  onShow() {},
  onHide() {}
}
</script>

<style>
/* Global Design Tokens */
page {
  --brand-500: #007AFF;
  --brand-300: #66ABFF;
  --brand-600: #0064D6;
  --text-800: #1D1D1F;
  --text-700: #3C3C43;
  --text-500: #6E6E73;
  --text-400: #8E8E93;
  --bg-50: #FFFFFF;
  --bg-200: #F2F2F7;
  --bg-300: #E5E5EA;
  --state-success: #34C759;
  --state-error: #FF3B30;
  --radius: 19.2rpx;
  --shadow-sm: 0 2rpx 4rpx -1rpx rgba(0, 0, 0, 0.05);

  font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Helvetica Neue', sans-serif;
  font-size: 28rpx;
  color: var(--text-800);
  background: var(--bg-50);
}

/* Reset */
view, text, image, scroll-view { box-sizing: border-box; }

/* Utility classes */
.page-container {
  min-height: 100vh;
  padding-bottom: calc(160rpx + env(safe-area-inset-bottom));
}

.section-title {
  display: flex;
  align-items: center;
  gap: 16rpx;
  font-size: 40rpx;
  font-weight: 600;
  color: var(--text-800);
  margin: 0 32rpx 24rpx;
  line-height: 1.25;
}

.section-title::before {
  content: '';
  display: block;
  width: 6rpx;
  height: 40rpx;
  border-radius: 4rpx;
  background: var(--brand-500);
  flex-shrink: 0;
}

.card {
  margin: 0 32rpx 24rpx;
  padding: 32rpx;
  border: 1rpx solid var(--bg-300);
  border-radius: var(--radius);
  background: var(--bg-50);
  box-shadow: var(--shadow-sm);
}

.btn-primary {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 88rpx;
  border-radius: 999rpx;
  background: var(--brand-500);
  color: #fff;
  font-size: 30rpx;
  font-weight: 600;
  border: none;
  padding: 0 48rpx;
  margin: 16rpx 32rpx;
}

.btn-secondary {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 88rpx;
  border-radius: 999rpx;
  background: var(--bg-200);
  color: var(--text-800);
  font-size: 30rpx;
  font-weight: 600;
  border: none;
  padding: 0 48rpx;
  margin: 16rpx 32rpx;
}
</style>
