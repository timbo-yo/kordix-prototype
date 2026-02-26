-- Enable Extensions
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS vector;

-- Central Intelligence Table
CREATE TABLE parcels (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  apn text UNIQUE,              -- Tax ID
  address text,
  lot_size_acres numeric,
  geom geometry(MultiPolygon, 4326),
  
  -- Scores
  score_mf_btr_mix int DEFAULT 0,
  score_storage int DEFAULT 0,
  score_retail int DEFAULT 0,
  score_flex int DEFAULT 0,
  is_split_candidate boolean DEFAULT false,
  
  -- AI Metadata
  shelf_context_summary text,
  is_flex_opportunity boolean DEFAULT false,
  
  -- Agent Tracking
  last_agent_id text,
  verification_status text DEFAULT 'Pending'
);

-- Development Pipeline (Scraped Data)
CREATE TABLE development_pipeline (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  case_number text,
  shelf_id text, 
  status text, 
  location geometry(Point, 4326),
  last_meeting_date date,
  sentiment_score float
);

-- Spatial Indexes
CREATE INDEX parcels_spatial_idx ON parcels USING GIST (geom);
CREATE INDEX pipeline_spatial_idx ON development_pipeline USING GIST (location);
