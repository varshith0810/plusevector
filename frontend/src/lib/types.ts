export type Platform = "reddit" | "x" | "huggingface" | "github" | "arxiv";

export interface SourceRef {
  platform: Platform;
  title: string;
  url: string;
  author?: string | null;
  published_at?: string | null;
  engagement: number;
  snippet: string;
  external_id: string;
}

export interface Trend {
  id: string;
  title: string;
  summary: string;
  why_trending: string;
  category: string;
  keywords: string[];
  earliness_score: number;
  momentum_score: number;
  combined_score: number;
  mention_count: number;
  total_engagement: number;
  source_platforms: Platform[];
  sources: SourceRef[];
  first_detected_at: string;
  last_seen_at: string;
  latest_item_at?: string | null;
}

export interface TrendListResponse {
  items: Trend[];
  total: number;
}

export interface SourceStatus {
  platform: Platform;
  label: string;
  ok: boolean;
  configured: boolean;
  items_ingested: number;
  error?: string | null;
  last_ingested_at?: string | null;
}

export interface PipelineStatus {
  running: boolean;
  last_run_at?: string | null;
  next_run_at?: string | null;
  auto_interval_seconds: number;
  trend_count: number;
  item_count: number;
  sources: SourceStatus[];
  last_log: string[];
}

export interface RefreshResponse {
  started: boolean;
  message: string;
}

export interface ScorePoint {
  run_at: string;
  earliness_score: number;
  momentum_score: number;
  combined_score: number;
  mention_count: number;
  total_engagement: number;
}

export interface TrendHistory {
  trend_id: string;
  title: string;
  points: ScorePoint[];
  delta_combined: number;
  delta_window_hours: number;
}

export interface AcceleratingTrend {
  id: string;
  title: string;
  category: string;
  combined_score: number;
  previous_combined: number;
  delta_combined: number;
  delta_window_hours: number;
  source_platforms: Platform[];
  points: ScorePoint[];
}

export interface AcceleratingResponse {
  items: AcceleratingTrend[];
}

export type Cadence = "daily" | "weekly";

export interface SubscribeResponse {
  ok: boolean;
  message: string;
  cadence: Cadence;
}

export interface UnsubscribeResponse {
  ok: boolean;
  message: string;
}
