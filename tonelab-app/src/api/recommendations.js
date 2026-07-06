import { get } from './request'

// Get personalized recommendations
export function getRecommendations(skinType) {
  return get('/recommendations', { skin_type: skinType })
}
