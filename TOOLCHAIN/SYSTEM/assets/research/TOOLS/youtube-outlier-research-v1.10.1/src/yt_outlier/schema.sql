PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;
PRAGMA auto_vacuum = INCREMENTAL;

CREATE TABLE IF NOT EXISTS runs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('created','running','paused','quota_paused','cancelled','completed','failed')),
  stage TEXT NOT NULL DEFAULT 'created', config_json TEXT NOT NULL,
  message TEXT, discovered_count INTEGER NOT NULL DEFAULT 0,
  enriched_count INTEGER NOT NULL DEFAULT 0, scored_count INTEGER NOT NULL DEFAULT 0,
  score_processed_count INTEGER NOT NULL DEFAULT 0, score_total_count INTEGER NOT NULL DEFAULT 0,
  score_current_video_id TEXT, api_profile TEXT NOT NULL DEFAULT 'legacy-default'
);
CREATE TABLE IF NOT EXISTS api_cache (
  cache_key TEXT PRIMARY KEY, endpoint TEXT NOT NULL, params_json TEXT NOT NULL,
  response_json TEXT NOT NULL, fetched_at TEXT NOT NULL, expires_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_api_cache_expiry ON api_cache(expires_at);
CREATE TABLE IF NOT EXISTS quota_usage (
  api_profile TEXT NOT NULL, usage_date TEXT NOT NULL,
  bucket TEXT NOT NULL CHECK(bucket IN ('search','general')), endpoint TEXT NOT NULL,
  estimated_units INTEGER NOT NULL DEFAULT 0, actual_units INTEGER NOT NULL DEFAULT 0,
  request_count INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY(api_profile, usage_date, bucket, endpoint)
);
-- A response receipt is inserted for every HTTP response, including errors. No API data or secrets.
CREATE TABLE IF NOT EXISTS provider_http_status (
  id INTEGER PRIMARY KEY AUTOINCREMENT, api_profile TEXT NOT NULL,
  endpoint TEXT NOT NULL, http_status INTEGER NOT NULL, observed_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS server_quota_exhaustions (
  api_profile TEXT NOT NULL,quota_date TEXT NOT NULL,bucket TEXT NOT NULL CHECK(bucket IN ('search','general')),
  endpoint TEXT NOT NULL,http_status INTEGER NOT NULL,reasons_json TEXT NOT NULL,message TEXT NOT NULL,
  reported_at TEXT NOT NULL,reset_at TEXT NOT NULL,
  PRIMARY KEY(api_profile,quota_date,bucket)
);
CREATE INDEX IF NOT EXISTS idx_server_quota_active ON server_quota_exhaustions(api_profile,quota_date,bucket);
CREATE TABLE IF NOT EXISTS channels (
  channel_id TEXT PRIMARY KEY, name TEXT, subscriber_count INTEGER,
  hidden_subscriber_count INTEGER NOT NULL DEFAULT 0, uploads_playlist_id TEXT,
  url TEXT NOT NULL, raw_json TEXT, first_seen_at TEXT NOT NULL, last_updated_at TEXT NOT NULL,
  channel_published_at TEXT, channel_video_count INTEGER
);
CREATE TABLE IF NOT EXISTS videos (
  video_id TEXT PRIMARY KEY, title TEXT, description TEXT, channel_id TEXT,
  publication_date TEXT, duration_seconds INTEGER, views INTEGER, likes INTEGER, comments INTEGER,
  thumbnail_url TEXT, default_language TEXT, default_audio_language TEXT,
  live_broadcast_content TEXT, detected_language TEXT, language_detection_source TEXT,
  language_confidence REAL, url TEXT NOT NULL, raw_json TEXT,
  first_seen_at TEXT NOT NULL, last_updated_at TEXT NOT NULL,
  FOREIGN KEY(channel_id) REFERENCES channels(channel_id)
);
CREATE INDEX IF NOT EXISTS idx_videos_channel_pub ON videos(channel_id, publication_date);
CREATE TABLE IF NOT EXISTS run_video_observations (
  run_id INTEGER NOT NULL,video_id TEXT NOT NULL,observed_at TEXT NOT NULL,
  title TEXT,description TEXT,channel_id TEXT,channel_name TEXT,subscriber_count INTEGER,
  publication_date TEXT,duration_seconds INTEGER,views INTEGER,likes INTEGER,comments INTEGER,
  thumbnail_url TEXT,default_language TEXT,default_audio_language TEXT,
  detected_language TEXT,language_detection_source TEXT,language_confidence REAL,
  PRIMARY KEY(run_id,video_id),FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_run_video_observations_run ON run_video_observations(run_id,video_id);
CREATE TABLE IF NOT EXISTS video_snapshots (
  video_id TEXT NOT NULL, observed_at TEXT NOT NULL, views INTEGER, likes INTEGER, comments INTEGER,
  PRIMARY KEY(video_id, observed_at), FOREIGN KEY(video_id) REFERENCES videos(video_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS search_matches (
  run_id INTEGER NOT NULL, video_id TEXT NOT NULL, query TEXT NOT NULL, search_order TEXT NOT NULL,
  duration_pass TEXT NOT NULL, best_position INTEGER NOT NULL,
  first_seen_at TEXT NOT NULL, last_seen_at TEXT NOT NULL, region_code TEXT NOT NULL,
  PRIMARY KEY(run_id, video_id, query, search_order, duration_pass),
  FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE,
  FOREIGN KEY(video_id) REFERENCES videos(video_id) ON DELETE CASCADE
);
-- This index is intentionally compatible with the pre-1.5 table so startup can migrate it safely.
CREATE INDEX IF NOT EXISTS idx_search_video ON search_matches(video_id);
CREATE TABLE IF NOT EXISTS run_videos (
  run_id INTEGER NOT NULL, video_id TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'discovered',
  exclusion_reason TEXT, PRIMARY KEY(run_id, video_id),
  FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE,
  FOREIGN KEY(video_id) REFERENCES videos(video_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS video_failures (
  run_id INTEGER NOT NULL, video_id TEXT NOT NULL, stage TEXT NOT NULL,
  channel_id TEXT, target_video_id TEXT, endpoint TEXT NOT NULL,
  status_code INTEGER, reason TEXT, message TEXT,
  first_seen_at TEXT NOT NULL, last_seen_at TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 1,
  PRIMARY KEY(run_id,video_id,stage), FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS baseline_samples (
  run_id INTEGER NOT NULL, target_video_id TEXT NOT NULL, sample_video_id TEXT NOT NULL,
  sample_age_days REAL NOT NULL, sample_views INTEGER NOT NULL, duration_ratio REAL NOT NULL,
  published_before_target INTEGER NOT NULL, selected INTEGER NOT NULL DEFAULT 1,
  PRIMARY KEY(run_id, target_video_id, sample_video_id),
  FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS scores (
  run_id INTEGER NOT NULL, video_id TEXT NOT NULL, outlier_score REAL,
  expected_views REAL, baseline_median_views REAL, baseline_sample_size INTEGER NOT NULL,
  score_method TEXT NOT NULL, score_reliable INTEGER NOT NULL,
  duration_match_method TEXT, model_slope REAL, model_mad_log REAL,
  raw_model_slope REAL, used_model_slope REAL, slope_clamp_direction TEXT, model_log_mad REAL,
  warning_flags TEXT, computed_at TEXT NOT NULL,
  PRIMARY KEY(run_id, video_id), FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS opportunity_scores (
 run_id INTEGER NOT NULL,video_id TEXT NOT NULL,opportunity_score REAL NOT NULL,opportunity_score_version TEXT NOT NULL,
 relative_component REAL NOT NULL,demand_component REAL NOT NULL,quality_component REAL NOT NULL,
 uncertainty_component REAL NOT NULL,age_component REAL NOT NULL,cross_channel_component REAL NOT NULL,
 recurrence_channels INTEGER NOT NULL,channel_concentration REAL NOT NULL,channel_repeat_count INTEGER NOT NULL,
 subscriber_context_factor REAL NOT NULL DEFAULT 1.0,computed_at TEXT NOT NULL,
 PRIMARY KEY(run_id,video_id),FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS query_metrics (
 run_id INTEGER NOT NULL,query TEXT NOT NULL,metrics_json TEXT NOT NULL,evidence_score REAL NOT NULL,
 rank_order INTEGER,computed_at TEXT NOT NULL,PRIMARY KEY(run_id,query),FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS relevance_reviews (
 run_id INTEGER NOT NULL,video_id TEXT NOT NULL,
 topic_relevance TEXT NOT NULL CHECK(topic_relevance IN ('relevant','irrelevant','uncertain')),
 review_status TEXT NOT NULL CHECK(review_status IN ('approved','rejected','needs_review')),
 relevance_reason TEXT,reviewed_at TEXT NOT NULL,
 PRIMARY KEY(run_id,video_id),
 FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE,
 FOREIGN KEY(video_id) REFERENCES videos(video_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_relevance_reviews_run_status ON relevance_reviews(run_id,review_status);

CREATE TABLE IF NOT EXISTS run_locks (
 lock_name TEXT PRIMARY KEY,run_id INTEGER,api_profile TEXT NOT NULL,pid INTEGER NOT NULL,hostname TEXT NOT NULL,
 acquired_at TEXT NOT NULL,heartbeat_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS archive_records (
 run_id INTEGER PRIMARY KEY,api_profile TEXT NOT NULL,archive_path TEXT NOT NULL,sha256 TEXT NOT NULL,
 created_at TEXT NOT NULL,cleaned_up INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS schema_meta (key TEXT PRIMARY KEY,value TEXT NOT NULL);
