<template>
  <div class="tools-page">
    <div class="bg-decoration">
      <div class="circle circle-1"></div>
      <div class="circle circle-2"></div>
    </div>

    <div class="page-header">
      <div class="icon-wrapper"><span class="icon">🧰</span></div>
      <h1 class="page-title">出行工具</h1>
      <p class="page-subtitle">天气查询 · POI 搜索 · 路线规划 · 地理编码</p>
    </div>

    <a-card class="tools-card" :bordered="false">
      <a-tabs v-model:activeKey="activeTab" size="large">
        <!-- ============ 天气查询 ============ -->
        <a-tab-pane key="weather" tab="🌤️ 天气查询">
          <div class="panel">
            <div class="search-row">
              <a-input
                v-model:value="weatherCity"
                size="large"
                placeholder="输入城市，例如：北京"
                allow-clear
                @press-enter="handleWeather"
              />
              <a-button type="primary" size="large" :loading="weatherLoading" @click="handleWeather">
                查询天气
              </a-button>
            </div>

            <a-spin :spinning="weatherLoading">
              <div v-if="weatherList.length" class="weather-grid">
                <a-card
                  v-for="item in weatherList"
                  :key="item.date"
                  size="small"
                  :bordered="false"
                  class="weather-card"
                >
                  <div class="weather-date">{{ item.date }}</div>
                  <div class="weather-main">
                    <span class="weather-icon">{{ weatherIcon(item.day_weather) }}</span>
                    <span class="weather-text">{{ item.day_weather }}</span>
                  </div>
                  <div class="weather-temp">
                    {{ item.day_temp }}°<span class="weather-temp-night"> / {{ item.night_temp }}°</span>
                  </div>
                  <div class="weather-meta">
                    夜间 {{ item.night_weather }} · {{ item.wind_direction }}风 {{ item.wind_power }}级
                  </div>
                </a-card>
              </div>
              <a-empty v-else-if="!weatherLoading" description="输入城市，查询未来几天天气" />
            </a-spin>
          </div>
        </a-tab-pane>

        <!-- ============ POI 搜索 ============ -->
        <a-tab-pane key="poi" tab="📍 POI 搜索">
          <div class="panel">
            <div class="search-row poi-row">
              <a-input
                v-model:value="poiKeywords"
                size="large"
                placeholder="关键词，例如：故宫 / 咖啡 / 酒店"
                allow-clear
                @press-enter="handlePoiSearch"
              />
              <a-input
                v-model:value="poiCity"
                size="large"
                placeholder="城市，例如：北京"
                allow-clear
                @press-enter="handlePoiSearch"
              />
              <a-checkbox v-model:checked="poiCityLimit">仅限本市</a-checkbox>
              <a-button type="primary" size="large" :loading="poiLoading" @click="handlePoiSearch">
                搜索
              </a-button>
            </div>

            <a-spin :spinning="poiLoading">
              <div v-if="poiList.length" class="poi-list">
                <a-card
                  v-for="item in poiList"
                  :key="item.id"
                  size="small"
                  :bordered="false"
                  class="poi-card"
                >
                  <div class="poi-head">
                    <span class="poi-name">{{ item.name }}</span>
                    <a-tag v-if="item.type" color="blue">{{ item.type.split(';')[0] }}</a-tag>
                  </div>
                  <div class="poi-address">📍 {{ item.address || '暂无地址' }}</div>
                  <div class="poi-foot">
                    <span v-if="item.tel">☎️ {{ item.tel }}</span>
                    <span v-if="item.location" class="poi-coord">
                      {{ item.location.longitude.toFixed(5) }}, {{ item.location.latitude.toFixed(5) }}
                    </span>
                    <a
                      v-if="item.location"
                      class="poi-link"
                      :href="amapMarkerUrl(item)"
                      target="_blank"
                      rel="noopener"
                    >
                      在地图中查看 →
                    </a>
                  </div>
                </a-card>
              </div>
              <a-empty v-else-if="!poiLoading" description="输入关键词和城市搜索地点" />
            </a-spin>
          </div>
        </a-tab-pane>

        <!-- ============ 路线规划 ============ -->
        <a-tab-pane key="route" tab="🧭 路线规划">
          <div class="panel">
            <a-form layout="vertical">
              <a-row :gutter="16">
                <a-col :xs="24" :md="12">
                  <a-form-item label="起点地址">
                    <a-input v-model:value="routeForm.origin_address" placeholder="例如：北京市朝阳区阜通东大街6号" />
                  </a-form-item>
                </a-col>
                <a-col :xs="24" :md="12">
                  <a-form-item label="终点地址">
                    <a-input v-model:value="routeForm.destination_address" placeholder="例如：北京市海淀区上地十街10号" />
                  </a-form-item>
                </a-col>
              </a-row>
              <a-row :gutter="16">
                <a-col :xs="24" :md="6">
                  <a-form-item label="起点城市">
                    <a-input v-model:value="routeForm.origin_city" placeholder="例如：北京" />
                  </a-form-item>
                </a-col>
                <a-col :xs="24" :md="6">
                  <a-form-item label="终点城市">
                    <a-input v-model:value="routeForm.destination_city" placeholder="例如：北京" />
                  </a-form-item>
                </a-col>
                <a-col :xs="24" :md="6">
                  <a-form-item label="出行方式">
                    <a-select v-model:value="routeForm.route_type">
                      <a-select-option value="walking">🚶 步行</a-select-option>
                      <a-select-option value="driving">🚗 驾车</a-select-option>
                      <a-select-option value="transit">🚇 公共交通</a-select-option>
                    </a-select>
                  </a-form-item>
                </a-col>
                <a-col :xs="24" :md="6" class="route-submit-col">
                  <a-button type="primary" size="large" block :loading="routeLoading" @click="handleRoute">
                    开始规划
                  </a-button>
                </a-col>
              </a-row>
            </a-form>

            <a-spin :spinning="routeLoading">
              <a-card v-if="routeInfo" :bordered="false" class="route-result">
                <div class="route-stats">
                  <div class="route-stat">
                    <div class="route-stat-value">{{ formatDistance(routeInfo.distance) }}</div>
                    <div class="route-stat-label">距离</div>
                  </div>
                  <div class="route-stat">
                    <div class="route-stat-value">{{ formatDuration(routeInfo.duration) }}</div>
                    <div class="route-stat-label">预计耗时</div>
                  </div>
                  <div class="route-stat">
                    <div class="route-stat-value">{{ routeTypeText(routeInfo.route_type) }}</div>
                    <div class="route-stat-label">出行方式</div>
                  </div>
                </div>
                <div class="route-desc">{{ routeInfo.description }}</div>
              </a-card>
            </a-spin>
          </div>
        </a-tab-pane>

        <!-- ============ 地理编码 ============ -->
        <a-tab-pane key="geo" tab="🗺️ 地理编码">
          <div class="panel">
            <div class="search-row poi-row">
              <a-input
                v-model:value="geoAddress"
                size="large"
                placeholder="输入结构化地址，例如：北京市朝阳区阜通东大街6号"
                allow-clear
                @press-enter="handleGeocode"
              />
              <a-input
                v-model:value="geoCity"
                size="large"
                placeholder="城市（可选）"
                allow-clear
                @press-enter="handleGeocode"
              />
              <a-button type="primary" size="large" :loading="geoLoading" @click="handleGeocode">
                转换坐标
              </a-button>
            </div>

            <a-spin :spinning="geoLoading">
              <a-card v-if="geoResult" :bordered="false" class="geo-result">
                <div class="geo-item">
                  <span class="geo-label">经度</span>
                  <span class="geo-value">{{ geoResult.longitude }}</span>
                </div>
                <div class="geo-item">
                  <span class="geo-label">纬度</span>
                  <span class="geo-value">{{ geoResult.latitude }}</span>
                </div>
                <a-button type="link" @click="openGeoMap">在地图中查看 →</a-button>
              </a-card>
              <a-empty v-else-if="!geoLoading" description="输入地址，获取经纬度坐标" />
            </a-spin>
          </div>
        </a-tab-pane>
      </a-tabs>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { message } from 'ant-design-vue'
import { fetchWeather, searchPOI, planRoute, geocodeAddress } from '@/services/api'
import type { Location, POIInfo, RouteInfo, WeatherInfo } from '@/types'

const activeTab = ref('weather')

// ---------- 天气 ----------
const weatherCity = ref('北京')
const weatherLoading = ref(false)
const weatherList = ref<WeatherInfo[]>([])

const weatherIcon = (text: string) => {
  if (text.includes('雨')) return '🌧️'
  if (text.includes('雪')) return '❄️'
  if (text.includes('云') || text.includes('阴')) return '☁️'
  if (text.includes('风')) return '🌬️'
  if (text.includes('雾') || text.includes('霾')) return '🌫️'
  return '☀️'
}

const handleWeather = async () => {
  const city = weatherCity.value.trim()
  if (!city) {
    message.warning('请输入城市名称')
    return
  }

  weatherLoading.value = true
  try {
    const res = await fetchWeather(city)
    weatherList.value = res.data || []
    if (res.success) {
      message.success(`已获取 ${weatherList.value.length} 天天气`)
    } else {
      message.warning(res.message || '未查询到天气数据')
    }
  } catch (error: any) {
    message.error(error.message || '天气查询失败')
  } finally {
    weatherLoading.value = false
  }
}

// ---------- POI 搜索 ----------
const poiKeywords = ref('故宫')
const poiCity = ref('北京')
const poiCityLimit = ref(true)
const poiLoading = ref(false)
const poiList = ref<POIInfo[]>([])

const handlePoiSearch = async () => {
  const keywords = poiKeywords.value.trim()
  const city = poiCity.value.trim()
  if (!keywords) {
    message.warning('请输入搜索关键词')
    return
  }
  if (!city) {
    message.warning('请输入城市')
    return
  }

  poiLoading.value = true
  try {
    const res = await searchPOI(keywords, city, poiCityLimit.value)
    poiList.value = res.data || []
    if (res.success) {
      message.success(`找到 ${poiList.value.length} 个地点`)
    } else {
      message.warning(res.message || '未找到相关地点')
    }
  } catch (error: any) {
    message.error(error.message || 'POI 搜索失败')
  } finally {
    poiLoading.value = false
  }
}

const amapMarkerUrl = (item: POIInfo) => {
  const location = item.location!
  return `https://uri.amap.com/marker?position=${location.longitude},${location.latitude}&name=${encodeURIComponent(item.name)}`
}

// ---------- 路线规划 ----------
const routeLoading = ref(false)
const routeInfo = ref<RouteInfo | null>(null)
const routeForm = reactive({
  origin_address: '',
  destination_address: '',
  origin_city: '北京',
  destination_city: '北京',
  route_type: 'walking' as 'walking' | 'driving' | 'transit'
})

const handleRoute = async () => {
  if (!routeForm.origin_address.trim() || !routeForm.destination_address.trim()) {
    message.warning('请填写起点和终点地址')
    return
  }
  if (routeForm.route_type === 'transit' && (!routeForm.origin_city.trim() || !routeForm.destination_city.trim())) {
    message.warning('公共交通路线需要填写起点和终点城市')
    return
  }

  routeLoading.value = true
  try {
    const res = await planRoute({
      origin_address: routeForm.origin_address.trim(),
      destination_address: routeForm.destination_address.trim(),
      origin_city: routeForm.origin_city.trim() || undefined,
      destination_city: routeForm.destination_city.trim() || undefined,
      route_type: routeForm.route_type
    })
    if (res.success && res.data) {
      routeInfo.value = res.data
      message.success('路线规划成功')
    } else {
      routeInfo.value = null
      message.warning(res.message || '未找到可用路线')
    }
  } catch (error: any) {
    message.error(error.message || '路线规划失败')
  } finally {
    routeLoading.value = false
  }
}

const formatDistance = (meters: number) =>
  meters >= 1000 ? `${(meters / 1000).toFixed(1)} 公里` : `${Math.round(meters)} 米`

const formatDuration = (seconds: number) => {
  const minutes = Math.round(seconds / 60)
  return minutes >= 60 ? `${Math.floor(minutes / 60)} 小时 ${minutes % 60} 分钟` : `${minutes} 分钟`
}

const routeTypeText = (type: string) => {
  if (type === 'driving') return '驾车'
  if (type === 'transit') return '公共交通'
  return '步行'
}

// ---------- 地理编码 ----------
const geoAddress = ref('')
const geoCity = ref('')
const geoLoading = ref(false)
const geoResult = ref<Location | null>(null)

const handleGeocode = async () => {
  const address = geoAddress.value.trim()
  if (!address) {
    message.warning('请输入地址')
    return
  }

  geoLoading.value = true
  try {
    const res = await geocodeAddress(address, geoCity.value.trim() || undefined)
    geoResult.value = res.data || null
    if (res.success && res.data) {
      message.success('地址转换成功')
    } else {
      message.warning(res.message || '未找到对应坐标')
    }
  } catch (error: any) {
    message.error(error.message || '地理编码失败')
  } finally {
    geoLoading.value = false
  }
}

const openGeoMap = () => {
  if (!geoResult.value) return
  window.open(
    `https://uri.amap.com/marker?position=${geoResult.value.longitude},${geoResult.value.latitude}&name=${encodeURIComponent(geoAddress.value)}`,
    '_blank'
  )
}
</script>

<style scoped>
.tools-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 50px 20px;
  position: relative;
  overflow: hidden;
}

.bg-decoration {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  overflow: hidden;
}

.circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
}

.circle-1 {
  width: 320px;
  height: 320px;
  top: -120px;
  right: -80px;
}

.circle-2 {
  width: 220px;
  height: 220px;
  bottom: -80px;
  left: -60px;
}

.page-header {
  text-align: center;
  color: #fff;
  margin-bottom: 32px;
  position: relative;
  z-index: 1;
}

.icon-wrapper {
  width: 72px;
  height: 72px;
  margin: 0 auto 16px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.18);
  display: flex;
  align-items: center;
  justify-content: center;
}

.icon {
  font-size: 36px;
}

.page-title {
  font-size: 34px;
  font-weight: 700;
  margin: 0 0 8px;
  color: #fff;
}

.page-subtitle {
  margin: 0;
  color: rgba(255, 255, 255, 0.85);
  font-size: 15px;
}

.tools-card {
  max-width: 1080px;
  margin: 0 auto;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
  position: relative;
  z-index: 1;
}

.panel {
  padding: 8px 4px 4px;
  min-height: 260px;
}

.search-row {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
}

.search-row :deep(.ant-input-affix-wrapper),
.search-row .ant-input {
  flex: 1;
  min-width: 200px;
}

.poi-row :deep(.ant-input-affix-wrapper) {
  min-width: 160px;
}

/* 天气 */
.weather-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(190px, 1fr));
  gap: 16px;
}

.weather-card {
  background: linear-gradient(160deg, #eef2ff 0%, #e6f0ff 100%);
  border-radius: 12px;
  text-align: center;
}

.weather-date {
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 8px;
}

.weather-main {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
}

.weather-icon {
  font-size: 24px;
}

.weather-temp {
  font-size: 26px;
  font-weight: 700;
  color: #4f46e5;
  margin: 8px 0;
}

.weather-temp-night {
  font-size: 17px;
  font-weight: 500;
  color: #9ca3af;
}

.weather-meta {
  font-size: 12px;
  color: #6b7280;
}

/* POI */
.poi-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 520px;
  overflow-y: auto;
  padding-right: 4px;
}

.poi-card {
  background: #f8fafc;
  border-radius: 10px;
  border-left: 4px solid #667eea;
}

.poi-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.poi-name {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}

.poi-address {
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 8px;
}

.poi-foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 14px;
  font-size: 12px;
  color: #9ca3af;
}

.poi-link {
  margin-left: auto;
  color: #667eea;
}

/* 路线 */
.route-submit-col {
  display: flex;
  align-items: flex-end;
  padding-bottom: 24px;
}

.route-result {
  margin-top: 8px;
  background: #f8fafc;
  border-radius: 12px;
}

.route-stats {
  display: flex;
  gap: 40px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.route-stat-value {
  font-size: 22px;
  font-weight: 700;
  color: #4f46e5;
}

.route-stat-label {
  font-size: 12px;
  color: #9ca3af;
}

.route-desc {
  font-size: 14px;
  color: #374151;
  line-height: 1.8;
}

/* 地理编码 */
.geo-result {
  background: #f8fafc;
  border-radius: 12px;
  max-width: 420px;
}

.geo-item {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px dashed #e5e7eb;
}

.geo-label {
  color: #6b7280;
}

.geo-value {
  font-weight: 600;
  color: #4f46e5;
}
</style>
