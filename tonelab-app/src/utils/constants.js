// 12 KFP-KCI skin type colors (light-to-medium skin tone palette)
export const SKIN_TYPE_COLORS = {
  bright_spring:  { hex: '#FDE8D0', cn: '亮春', en: 'Bright Spring',  kr: '봄 브라이트' },
  warm_spring:    { hex: '#F5D5B8', cn: '暖春', en: 'Warm Spring',    kr: '봄 웜' },
  soft_spring:    { hex: '#F9D4C1', cn: '柔春', en: 'Soft Spring',    kr: '봄 소프트' },
  bright_summer:  { hex: '#F2D1E0', cn: '亮夏', en: 'Bright Summer',  kr: '여름 브라이트' },
  cool_summer:    { hex: '#D8DDE8', cn: '冷夏', en: 'Cool Summer',    kr: '여름 쿨' },
  soft_summer:    { hex: '#E0D8CF', cn: '柔夏', en: 'Soft Summer',    kr: '여름 소프트' },
  bright_autumn:  { hex: '#F0C896', cn: '亮秋', en: 'Bright Autumn',  kr: '가을 브라이트' },
  warm_autumn:    { hex: '#E0A870', cn: '暖秋', en: 'Warm Autumn',    kr: '가을 웜' },
  soft_autumn:    { hex: '#D4C4A0', cn: '柔秋', en: 'Soft Autumn',    kr: '가을 소프트' },
  bright_winter:  { hex: '#E8C4C4', cn: '亮冬', en: 'Bright Winter',  kr: '겨울 브라이트' },
  cool_winter:    { hex: '#C8D8E8', cn: '冷冬', en: 'Cool Winter',    kr: '겨울 쿨' },
  deep_winter:    { hex: '#8B7D6B', cn: '深冬', en: 'Deep Winter',    kr: '겨울 딥' }
}

// Ordered list for pie chart rendering
export const SKIN_TYPE_ORDER = [
  'bright_spring', 'warm_spring', 'soft_spring',
  'bright_summer', 'cool_summer', 'soft_summer',
  'bright_autumn', 'warm_autumn', 'soft_autumn',
  'bright_winter', 'cool_winter', 'deep_winter'
]

// Seasons grouping
export const SEASONS = {
  spring: { label: '春季', types: ['bright_spring', 'warm_spring', 'soft_spring'] },
  summer: { label: '夏季', types: ['bright_summer', 'cool_summer', 'soft_summer'] },
  autumn: { label: '秋季', types: ['bright_autumn', 'warm_autumn', 'soft_autumn'] },
  winter: { label: '冬季', types: ['bright_winter', 'cool_winter', 'deep_winter'] }
}
