-- Chunks with full-text vectors, and embeddings per model.
-- Vector search is exact (sequential scan): the corpus is a few thousand rows, dimensions differ
-- between embedders, and an approximate index would cap recall for no measurable gain.

CREATE TABLE IF NOT EXISTS chunks (
    id            text PRIMARY KEY,
    provision_id  text    NOT NULL,
    lang          text    NOT NULL,
    version       text    NOT NULL,
    kind          text    NOT NULL,
    binding       boolean NOT NULL,
    sources       text[]  NOT NULL,
    heading       text    NOT NULL,
    text          text    NOT NULL,
    embed_text    text    NOT NULL,
    embed_sha256  text    NOT NULL,
    cross_refs    text[]  NOT NULL,
    tsv           tsvector NOT NULL
);

CREATE INDEX IF NOT EXISTS chunks_tsv_idx ON chunks USING gin (tsv);
CREATE INDEX IF NOT EXISTS chunks_lang_provision_idx ON chunks (lang, provision_id);

CREATE TABLE IF NOT EXISTS embeddings (
    chunk_id     text   NOT NULL REFERENCES chunks (id) ON DELETE CASCADE,
    model        text   NOT NULL,
    text_sha256  text   NOT NULL,
    embedding    vector NOT NULL,
    PRIMARY KEY (chunk_id, model)
);
