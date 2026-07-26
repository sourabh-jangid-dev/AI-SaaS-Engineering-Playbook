# 👤 Human-in-the-Loop Approval & Escalation Pattern

## Overview
This design pattern provides escalation queues and human review triggers for low-confidence AI scoring decisions or sensitive operational mutations.

```
[Inbound Data] ──> [AI Decision Engine]
                         │
                         ├── (High Confidence >= 80) ──> [Auto Execute]
                         │
                         └── (Low Confidence < 80)  ──> [Approval Queue Table]
                                                                  │
                                                       [Slack / Admin Alert]
                                                                  │
                                                       [Human Review / Approve]
                                                                  │
                                                       [Resume Workflow]
```

## Database Schema Blueprint

```sql
CREATE TABLE public.human_approvals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_id TEXT NOT NULL,
    action_required TEXT NOT NULL,
    ai_confidence FLOAT NOT NULL,
    payload JSONB NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending_review', -- pending_review | approved | rejected
    reviewed_by TEXT,
    reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);
```
