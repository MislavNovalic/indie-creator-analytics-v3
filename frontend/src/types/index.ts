export interface User {
  id: string
  email: string
  display_name: string | null
  is_active: boolean
  created_at: string
}

export interface Channel {
  id: string
  name: string
  handle: string | null
  platform: string
  description: string | null
  category: string | null
  color: string
  subscriber_count: number
  total_views: number
  video_count: number
  created_at: string
}

export interface Video {
  id: string
  channel_id: string
  title: string
  external_id: string | null
  published_at: string | null
  views: number
  likes: number
  comments: number
  duration_secs: number
  tags: string[]
}

export interface MetricPoint {
  date: string
  subscribers: number
  daily_views: number
  watch_time_hrs: number
  impressions: number
  ctr: number
}

export interface ChannelMetricsResponse {
  channel_id: string
  channel_name: string
  days: number
  data: MetricPoint[]
}

export interface VideoMetricPoint {
  date: string
  views: number
  likes: number
  comments: number
}
