import { get } from './request'

// Get all 12 skin types
export function getSkinTypes() {
  return get('/skin-types')
}

// Get single skin type detail
export function getSkinTypeDetail(typeId) {
  return get(`/skin-types/${typeId}`)
}
