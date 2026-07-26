# 🔍 Retrieval-Augmented Generation (RAG) Pattern

## Overview
This design pattern governs document chunking, embedding generation, vector similarity search using PostgreSQL `pgvector`, and context augmentation for LLMs.

```
[Document Ingestion] ──> [Chunking Strategy] ──> [Generate Embeddings] ──> [pgvector Store]
                                                                                │
[User Query] ──────> [Query Embedding] ──────> [Cosine Search] ─────────────────┘
                                                       │
                                            [Augmented Prompt] ──> [LLM Generation]
```

## Production Guidelines

1. **Chunking Strategy:** Use overlapping chunks (e.g., 512 tokens with 50-token overlap) to preserve semantic boundaries across cuts.
2. **Metadata Filtering:** Always filter vector queries by tenant/organization ID to enforce multi-tenant isolation.
3. **Fallback Policy:** If vector distance threshold is above 0.75 (low relevance), instruct the LLM to reply with "Insufficient context" rather than hallucinating.

## SQL / Vector Schema Blueprint

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE public.document_chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID NOT NULL,
    document_id UUID NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    embedding vector(1536), -- e.g. text-embedding-3-small
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);

CREATE INDEX idx_chunks_embedding ON public.document_chunks 
USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- Vector Search Function
CREATE OR REPLACE FUNCTION match_chunks(
    p_org_id UUID,
    p_embedding vector(1536),
    p_match_threshold FLOAT,
    p_match_count INT
)
RETURNS TABLE (id UUID, content TEXT, similarity FLOAT)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public, pg_temp AS $$
    SELECT 
        id, content, 
        1 - (document_chunks.embedding <=> p_embedding) AS similarity
    FROM public.document_chunks
    WHERE org_id = p_org_id
      AND 1 - (document_chunks.embedding <=> p_embedding) > p_match_threshold
    ORDER BY document_chunks.embedding <=> p_embedding
    LIMIT p_match_count;
$$;
```
