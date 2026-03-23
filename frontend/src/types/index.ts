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

// ── Phase 2: Analytics ────────────────────────────────────────────────────

export interface MomentumScore {
  score: number
  velocity_score: number
  ctr_score: number
  watch_time_score: number
  label: string
  trend: 'up' | 'down' | 'stable'
}

export interface VideoBreakout {
  video_id: string
  title: string
  breakout_type: 'viral' | 'spike' | 'evergreen'
  performance_ratio: number
  published_at: string | null
  views: number
}

export interface MomentumResponse {
  channel_id: string
  channel_name: string
  momentum: MomentumScore
  breakout_videos: VideoBreakout[]
}

export interface DecayPoint {
  day: number
  views: number
  normalized: number
}

export interface VideoDecayCurve {
  video_id: string
  title: string
  decay_type: 'spike' | 'steady' | 'evergreen'
  decay_coefficient: number
  peak_views: number
  curve: DecayPoint[]
}

export interface DecayResponse {
  channel_id: string
  channel_name: string
  curves: VideoDecayCurve[]
}

export interface ChannelComparisonData {
  id: string
  name: string
  color: string
  data: number[]
}

export interface ComparisonResponse {
  metric: string
  dates: string[]
  channels: ChannelComparisonData[]
}

// ── Phase 3: Platforms ────────────────────────────────────────────────────

export interface PlatformConnection {
  id: string
  platform: string
  status: string
  connected_at: string
  stats: Record<string, unknown>
}

export interface PlatformMetricPoint {
  date: string
  data: Record<string, number>
}

export interface ResonanceTheme {
  theme: string
  scores: Record<string, number>
  description: string
}

export interface ResonanceMapResponse {
  platforms: string[]
  themes: ResonanceTheme[]
  insight: string
}

// ── Phase 4: Insights ─────────────────────────────────────────────────────

export interface Goal {
  id: string
  label: string
  metric: string
  target_value: number
  current_value: number
  color: string
  eta: string | null
  is_completed: boolean
  channel_id: string | null
}

export interface AnomalyItem {
  type: string
  severity: string
  title: string
  description: string
  metric: string
  change_pct: number
}

export interface ContentGap {
  topic: string
  reasoning: string
  estimated_demand: string
  related_to: string
}

export interface WeeklyBriefResponse {
  channel_id: string
  channel_name: string
  brief: string
  generated_by: string
  period: string
}
