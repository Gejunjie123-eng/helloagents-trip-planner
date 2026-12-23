// 类型定义

export interface Location {
  longitude: number
  latitude: number
}

export interface Attraction {
  name: string
  address: string
  location: Location
  visit_duration: number
  description: string
  category?: string
  rating?: number
  image_url?: string
  ticket_price?: number
}

export interface Meal {
  type: 'breakfast' | 'lunch' | 'dinner' | 'snack'
  name: string
  address?: string
  location?: Location
  description?: string
  estimated_cost?: number
}

export interface Hotel {
  name: string
  address: string
  location?: Location
  price_range: string
  rating: string
  distance: string
  type: string
  estimated_cost?: number
}

export interface Budget {
  total_attractions: number
  total_hotels: number
  total_meals: number
  total_transportation: number
  total: number
}

export interface DayPlan {
  date: string
  day_index: number
  description: string
  transportation: string
  accommodation: string
  hotel?: Hotel
  attractions: Attraction[]
  meals: Meal[]
}

export interface WeatherInfo {
  date: string
  day_weather: string
  night_weather: string
  day_temp: number
  night_temp: number
  wind_direction: string
  wind_power: string
}

export interface TripPlan {
  city: string
  start_date: string
  end_date: string
  days: DayPlan[]
  weather_info: WeatherInfo[]
  overall_suggestions: string
  budget?: Budget
}

export interface TripFormData {
  city: string
  start_date: string
  end_date: string
  travel_days: number
  transportation: string
  accommodation: string
  preferences: string[]
  free_text_input: string
}

export interface TripPlanResponse {
  success: boolean
  message: string
  data?: TripPlan
}

// ============ 出行工具相关类型 ============

export interface POIInfo {
  id: string
  name: string
  type: string
  address: string
  location?: Location | null
  tel?: string | null
}

export interface RouteInfo {
  distance: number
  duration: number
  route_type: string
  description: string
}

export interface RouteRequest {
  origin_address: string
  destination_address: string
  origin_city?: string
  destination_city?: string
  route_type: 'walking' | 'driving' | 'transit'
}

export interface POISearchResponse {
  success: boolean
  message: string
  data: POIInfo[]
}

export interface WeatherResponse {
  success: boolean
  message: string
  data: WeatherInfo[]
}

export interface RouteResponse {
  success: boolean
  message: string
  data?: RouteInfo | null
}

export interface GeocodeResponse {
  success: boolean
  message: string
  data?: Location | null
}

