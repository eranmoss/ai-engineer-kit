-- The corpus index: chunks of the declared repositories, with the commit each came from.
--
-- cookbook §9.7 (identity keys, full provenance) · §9.8 (stamp what produced a result) · status: Adopting · purpose: pgvector schema for the corpus index, with per-chunk provenance
--
-- pgvector is already proven in this workspace (integration-hub migration 035) and the
-- Azure prerequisite is already met on this server: azure.extensions includes VECTOR.
-- Without that allow-list at server level, CREATE EXTENSION fails no matter what the
-- role can do. Someone paid for that lesson once; it is written down here so nobody
-- pays twice.
--
-- 384 dimensions to match all-MiniLM-L6-v2, which runs locally through
-- @xenova/transformers: no API, no key, no per-document cost. For a corpus that is
-- re-embedded on every sync, that matters more than a few points of quality.
--
-- Idempotent throughout. Safe to run on every boot.

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS corpus_chunk (
  id           bigserial PRIMARY KEY,

  -- Identity, never content. A chunk is (repo, path, ordinal): stable across a re-sync
  -- even when the text under it changes. Keying on a content hash would make the same
  -- paragraph a different row every time someone fixes a typo, and every citation
  -- pointing at it would rot. §9.7, measured elsewhere at 5,472 contradictions.
  repo         text    NOT NULL,
  path         text    NOT NULL,
  ordinal      int     NOT NULL,

  heading      text,
  content      text    NOT NULL,
  tokens       int     NOT NULL,
  embedding    vector(384),

  -- Provenance, so an answer can say which state of the world it came from, and so a
  -- stale chunk is detectable rather than merely old. content_sha is for staleness
  -- ONLY; it is never identity.
  commit_sha   text    NOT NULL,
  git_ref      text    NOT NULL,
  content_sha  text    NOT NULL,
  synced_at    timestamptz NOT NULL,
  run_id       text    NOT NULL,

  UNIQUE (repo, path, ordinal)
);

-- Cosine, because the embeddings are normalised and the question is similarity of
-- meaning rather than magnitude.
CREATE INDEX IF NOT EXISTS corpus_chunk_embedding_idx
  ON corpus_chunk USING hnsw (embedding vector_cosine_ops);

CREATE INDEX IF NOT EXISTS corpus_chunk_repo_idx ON corpus_chunk (repo, path);
CREATE INDEX IF NOT EXISTS corpus_chunk_run_idx  ON corpus_chunk (run_id);

-- One row per sync, so "which run produced this" is answerable and a half-finished
-- sync is visible instead of silently serving a partial corpus (§9.8: fail fast, not
-- soft; stamp a run id on every row a run writes).
CREATE TABLE IF NOT EXISTS corpus_run (
  run_id       text PRIMARY KEY,
  started_at   timestamptz NOT NULL,
  finished_at  timestamptz,
  ok           boolean,
  sources      jsonb NOT NULL,
  chunks       int,
  note         text
);
