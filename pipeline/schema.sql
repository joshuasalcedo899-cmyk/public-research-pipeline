CREATE TABLE IF NOT EXISTS research_records (
 source TEXT NOT NULL, external_id TEXT NOT NULL, url TEXT NOT NULL,
 title TEXT NOT NULL, body TEXT NOT NULL DEFAULT '', published_at TIMESTAMPTZ,
 collected_at TIMESTAMPTZ NOT NULL, tags JSONB NOT NULL DEFAULT '[]',
 metadata JSONB NOT NULL DEFAULT '{}', PRIMARY KEY(source, external_id)
);
CREATE INDEX IF NOT EXISTS research_records_collected_idx ON research_records(collected_at);
CREATE INDEX IF NOT EXISTS research_records_tags_idx ON research_records USING GIN(tags);
