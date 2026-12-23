import axios from 'axios'
import type {
  TripFormData,
  TripPlanResponse,
  POISearchResponse,
  WeatherResponse,
  RouteRequest,
  RouteResponse,
  GeocodeResponse
} from '@/types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000, // 5分钟超时（多 Agent + MCP 工具链耗时较长）
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
apiClient.interceptors.request.use(
  (config) => {
    console.log('发送请求:', config.method?.toUpperCase(), config.url)
    return config
  },
  (error) => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
apiClient.interceptors.response.use(
  (response) => {
    console.log('收到响应:', response.status, response.config.url)
    return response
  },
  (error) => {
    console.error('响应错误:', error.response?.status, error.message)
    return Promise.reject(error)
  }
)

/**
 * 生成旅行计划
 */
export async function generateTripPlan(formData: TripFormData): Promise<TripPlanResponse> {
  try {
    const response = await apiClient.post<TripPlanResponse>('/api/trip/plan', formData)
    return response.data
  } catch (error: any) {
    console.error('生成旅行计划失败:', error)
    throw new Error(error.response?.data?.detail || error.message || '生成旅行计划失败')
  }
}

/**
 * 健康检查
 */
export async function healthCheck(): Promise<any> {
  try {
    const response = await apiClient.get('/health')
    return response.data
  } catch (error: any) {
    console.error('健康检查失败:', error)
    throw new Error(error.message || '健康检查失败')
  }
}

/**
 * 查询城市天气
 */
export async function fetchWeather(city: string): Promise<WeatherResponse> {
  try {
    const response = await apiClient.get<WeatherResponse>('/api/map/weather', {
      params: { city }
    })
    return response.data
  } catch (error: any) {
    console.error('天气查询失败:', error)
    throw new Error(error.response?.data?.detail || error.message || '天气查询失败')
  }
}

/**
 * 搜索POI
 */
export async function searchPOI(
  keywords: string,
  city: string,
  citylimit = true
): Promise<POISearchResponse> {
  try {
    const response = await apiClient.get<POISearchResponse>('/api/map/poi', {
      params: { keywords, city, citylimit }
    })
    return response.data
  } catch (error: any) {
    console.error('POI搜索失败:', error)
    throw new Error(error.response?.data?.detail || error.message || 'POI搜索失败')
  }
}

/**
 * 规划路线
 */
export async function planRoute(payload: RouteRequest): Promise<RouteResponse> {
  try {
    const response = await apiClient.post<RouteResponse>('/api/map/route', payload)
    return response.data
  } catch (error: any) {
    console.error('路线规划失败:', error)
    throw new Error(error.response?.data?.detail || error.message || '路线规划失败')
  }
}

/**
 * 地理编码(地址转坐标)
 */
export async function geocodeAddress(address: string, city?: string): Promise<GeocodeResponse> {
  try {
    const response = await apiClient.get<GeocodeResponse>('/api/map/geo', {
      params: { address, city: city || undefined }
    })
    return response.data
  } catch (error: any) {
    console.error('地理编码失败:', error)
    throw new Error(error.response?.data?.detail || error.message || '地理编码失败')
  }
}

export default apiClient

