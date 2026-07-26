# ⚡ Supabase RPC, Advisory Locking & RLS Pattern

## Overview
This design pattern provides zero-race-condition state management using PostgreSQL Row-Level Security (RLS), versioned Stored Procedures (RPCs), advisory locks, and fencing tokens.

```
[Inbound Request] ──> [Call RPC reserve_item_v1]
                              │
                              ├──> [pg_advisory_xact_lock] (Serialize per entity)
                              ├──> [Check Active Fencing Token]
                              ├──> [State Machine Verification]
                              └──> [Return Action: OWNER | DUPLICATE | RECOVERY]
```

## Production Guidelines

1. **RPC Security:** Declare functions with `SECURITY DEFINER SET search_path = public, pg_temp` to prevent search_path manipulation attacks.
2. **Table Isolation:** Revoke direct `SELECT`/`INSERT`/`UPDATE` permissions from `public`, `anon`, and `authenticated` roles on operational tables. Force all operations through versioned RPC functions.
3. **Fencing Tokens:** Generate a unique `UUID` `owner_token` upon reservation acquisition to prevent stale task execution overwrites.

## Hardened SQL Blueprint

```sql
CREATE OR REPLACE FUNCTION public.reserve_lead_v1(
    p_email_normalized TEXT,
    p_request_id TEXT,
    p_lead_id TEXT
)
RETURNS TABLE (
    action TEXT,
    owner_token UUID,
    status TEXT
)
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public, pg_temp
AS $$
DECLARE
    v_now TIMESTAMPTZ := clock_timestamp();
    v_token UUID := gen_random_uuid();
BEGIN
    -- Transaction-level advisory lock on normalized email hash
    PERFORM pg_advisory_xact_lock(hashtextextended(p_email_normalized, 20260720));

    -- Lock and inspect existing state...
    -- Return atomic ownership token
    RETURN QUERY SELECT 'OWNER'::TEXT, v_token, 'processing'::TEXT;
END;
$$;
```
