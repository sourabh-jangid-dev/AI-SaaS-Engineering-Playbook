# 🔍 PROJECT POSTMORTEM — LeadIQ-AI

**Document Type:** Production Engineering Audit  
**Audit Date:** 2026-07-26  
**Auditor Role:** Principal Software Architect / Staff Engineer  
**Scope:** Complete repository analysis — every file, commit, architecture decision, and debugging artifact

---

## 1. Timeline & Milestones

| Date | Commit | Milestone | Significance |
|---|---|---|---|
| 2026-07-17 | `d5605d1` | Node 04: Prompt Builder | First code node — project begins |
| 2026-07-17 | `58efd61` | Node 05: LLM Transport | Gemini API integration |
| 2026-07-17 | `7cfef8e` | Node 06: AI Contract Validation | JSON parsing and schema enforcement |
| 2026-07-17 | `92717ee` | Node 07: Routing Metadata | Tier-based dispatch logic |
| 2026-07-18 | `d3492d8` | Full AI Pipeline (v1.0) | Nodes 1–7 assembled |
| 2026-07-18 | `31fd90a` | Downstream Integrations (v1.1) | Sheets, Slack, Gmail integration |
| 2026-07-18 | `c150c28` | Production Hardening (v1.2) | Dedup, health checks, schemas |
| 2026-07-19 | `5eddffd` | Google Sheets Fix #1 | Empty-match bug patched |
| 2026-07-19 | `2c8f604` | Response Node Fix | Duplicate path error handling |
| 2026-07-19 | `5dc2e39` | Google Sheets Fix #2 | Lookup operation corrected |
| 2026-07-19 | `9d2f166` | Google Sheets Fix #3 | v4 schema configuration |
| 2026-07-21 | `65a2377` | n8n 2.30.8 Migration | Node version bumps |
| 2026-07-21 | `449e84c` | Code Node Compat Fix | Post-migration patch |
| 2026-07-21 | `4fda506` | Migration Script Enhancement | Dynamic version detection |
| 2026-07-22 | `31af0e1` | Repository Hygiene | Archive cleanup |
| 2026-07-22 | `b7dcf00` | Final Fix | Import path and env var correction |

**Total Calendar Days:** 6 days (July 17–22)  
**Total Commits:** 16  
**Estimated Development Hours:** ~60–80 hours

---

## 2. Biggest Mistakes

### Mistake #1: `.env` File Committed with Real Secrets 🔴 CRITICAL

**What happened:** The `.env` file contains a real Gemini API key (`[REDACTED_GEMINI_KEY]`), a real Google Sheets spreadsheet ID, and real Supabase keys. Despite `.gitignore` listing `.env`, the file is present in the working directory and was accessible during this audit.

**Root cause:** No pre-commit hook to block secrets. Manual reliance on `.gitignore` without automated enforcement. The Supabase keys appear to be demo/local keys (supabase-demo issuer) but the Gemini key is a real production credential.

**Impact:** Any repository fork or collaborator gains API access. The Gemini key could incur charges. The Supabase service role key grants full database admin access.

**Time wasted:** 0 hours (wasn't caught until audit), but potential cost is unlimited (credential abuse).

**Prevention:** Install `git-secrets`, `trufflehog`, or `gitleaks` as pre-commit hooks. Use a secrets manager. Never store real keys in the repo root.

---

### Mistake #2: Google Sheets Node Configuration Consumed 4 Commits (25% of Total)

**What happened:** Four consecutive commits (July 19) were dedicated to fixing the Google Sheets n8n node. The node's Resource Locator mode (`__rl: true`, `mode: "name"`) attempted API lookups during parameter extraction, crashing without credentials.

**Root cause:** Insufficient understanding of n8n's Google Sheets node internals. The team iterated in production (commit-test-fix cycles) rather than reading n8n source code or documentation first.

**Time wasted:** Estimated 4–8 hours of debugging across 4 commits. The archived `GOOGLE_SHEETS_FIX_REPORT.md` describes the investigation trail.

**Better solution:** Read the n8n Google Sheets node source code first. Use `typeVersion: 4.4` with direct string parameters from the start. Test with real credentials in a staging environment before committing.

**Prevention:** Before integrating any n8n node, read its documentation AND test it manually in the n8n editor with real credentials. Never push untested node configurations.

---

### Mistake #3: No CI/CD Pipeline

**What happened:** All 16 commits were pushed directly to `main`. No branch protection, no pull requests, no automated tests, no CI/CD.

**Root cause:** Solo developer velocity prioritized over process. "Move fast" mentality without guardrails.

**Impact:** Broken commits reached `main` repeatedly (4 fix commits in a row). No automated regression detection. No code review.

**Prevention:** Set up GitHub Actions from day 1 — even a basic `node tests/run_tests.js` step would have caught issues before merge.

---

### Mistake #4: Email Reply Prompt is a Placeholder

**What happened:** `prompts/email_reply.md` contains `[PROMPT CONTENT WILL BE ADDED IN M2]`. The Gmail node sends emails but has no AI-generated content — the prompt was never implemented.

**Root cause:** Feature was scoped for Milestone 2 but the milestone was never completed. The placeholder was committed and forgotten.

**Impact:** The Gmail follow-up sends a template, not a personalized AI-generated response. The README claims "personalized follow-up emails" which is partially misleading.

---

### Mistake #5: `.archive` Directory Contains 27 Snapshot JSON Files Totaling ~600KB

**What happened:** The `.archive/snapshots/` directory contains 27 JSON files including full n8n workflow exports (`wf.json` at 97KB, `workflow_export.json` at 136KB), error dumps, and iterative lead test objects (`lead_obj.json` through `lead_obj_16.json`).

**Root cause:** Debugging by exporting and re-importing workflow JSON manually. No structured debugging methodology.

**Time wasted:** Estimated 6–10 hours of manual export/import/inspect cycles. The `migration-toolchain/` directory has 13 one-off Python scripts for patching, fixing, and restoring workflows.

**Prevention:** Use n8n's built-in execution history. Use version-controlled workflow JSON from the start. Never dump debug artifacts into the repo.

---

### Mistake #6: Prompt Divergence Between Contract and Implementation

**What happened:** The AI contract in `prompts/lead_scoring.md` defines a system prompt + user template architecture. But `node_04_build_prompt.js` embeds a different, self-contained prompt that doesn't match the documented contract. The system prompt from Section 1 of the contract is never used.

**Root cause:** The contract was written as a design spec, then the implementation diverged. No automated test validates prompt-contract consistency.

**Impact:** Documentation becomes misleading. Future developers will read the contract and expect the implementation to match.

---

## 3. Root Cause Analysis

### Why the Google Sheets saga happened
The n8n node ecosystem uses "Resource Locator" objects that perform pre-execution API calls. When credentials aren't configured, these calls crash silently at the parameter extraction layer — not at the execution layer. This is poorly documented by n8n. **Root cause: platform knowledge gap + no staging environment.**

### Why secrets were exposed
No automated secret scanning in the development workflow. The `.gitignore` pattern works only when the file hasn't been staged. If `.env` was ever `git add`'d before `.gitignore` was in place, it would remain tracked. **Root cause: no pre-commit hooks + no secret scanning.**

### Why migration required 3 commits
The n8n 2.30.8 migration (July 21) required upgrading node type versions across 43 nodes. The team wrote custom JavaScript migration scripts (`scripts/build_workflow_json.js`, `scripts/migrate_n8n_2308.js`) instead of using n8n's built-in import/export compatibility. **Root cause: over-engineering a simple task + insufficient platform knowledge.**

---

## 4. Architecture Mistakes

| Mistake | Severity | Impact |
|---|---|---|
| No backend API server — all logic lives in n8n Code nodes | Medium | Business logic is trapped in n8n's execution environment, untestable outside n8n |
| Google Sheets as primary audit log | Medium | Not queryable, not indexable, 10M cell limit, no concurrent write safety |
| No caching layer | Low | Every non-duplicate request hits Gemini — no local caching of scoring decisions |
| Synchronous webhook processing | Medium | Caller blocks for 2–3 seconds per request; will not scale beyond ~500 RPM |
| No rate limiting on webhook endpoint | High | Public endpoint with no authentication or rate limiting |
| Single-tenant architecture | Medium | Cannot serve multiple clients without duplicating the entire stack |

---

## 5. What Worked Extremely Well

### ✅ Database Design: Reservation Model
The `reserve_lead_v1` / `complete_lead_v1` RPC architecture is **production-grade**. The use of advisory locks, fencing tokens, lease expiry, and explicit state machines demonstrates senior-level database engineering. The pgTAP test suite validates 16 assertions including concurrency behavior. This is the strongest component in the entire project.

### ✅ AI Contract Documentation
The `prompts/lead_scoring.md` document is exemplary. It defines system prompt, user template, output schema, validation rules, error handling, priority reconciliation, version history, and runtime configuration in a single, atomic contract. This level of prompt engineering documentation is rare even in production AI systems.

### ✅ Structured Commit Messages
All commits follow Conventional Commits format (`feat:`, `fix:`, `chore:`, `docs:`). This enables automated changelog generation and makes git history readable.

### ✅ Schema Validation at Every Layer
Input validation (Node 02), normalization (Node 03), AI output validation (Node 06), and database constraints all enforce the data contract independently. Defense in depth.

### ✅ Comprehensive Documentation Suite
14 documents in `/docs`, 10 portfolio materials, 4 business documents, README with Mermaid diagrams, architecture decision records, and a production checklist. Documentation-to-code ratio is exceptionally high.

### ✅ Test Infrastructure
The pgTAP database test suite, the JavaScript unit test runner, the Python schema validator, and the test lead generator collectively form a solid testing foundation — even if coverage could be expanded.

---

## 6. What Should Never Happen Again

1. **Never commit real API keys** — not even "just for local testing"
2. **Never push 4 fix commits in a row to main** — use a feature branch
3. **Never build migration tooling for a 16-commit project** — it's over-engineering
4. **Never leave placeholder prompts in production** — either implement or remove
5. **Never debug by exporting JSON snapshots** — use n8n's execution history
6. **Never skip CI/CD** — even `echo "tests pass"` is better than nothing
7. **Never diverge implementation from documented contracts** — test for consistency

---

## 7. Database Mistakes

| Issue | Details |
|---|---|
| `ghl_contact_id` and `ghl_opportunity_id` columns exist | GoHighLevel CRM fields are in the schema but never used. Dead columns. |
| No partitioning strategy | `leads` table will grow linearly with no archival mechanism |
| `notification_time_ms` shared between Slack and Gmail | Column collision — two integrations overwrite the same timing field |

---

## 8. Performance Mistakes

| Issue | Impact | Solution |
|---|---|---|
| No performance metrics collected | TEST_RESULTS.md says "Execution Latency: Not measured" | Add timing instrumentation |
| Full lead payload sent to Google Sheets | Sheets API latency increases with payload size | Send only essential fields |
| No connection pooling for Supabase | Each n8n execution creates a new HTTP connection | Use persistent connections |

---

## 9. Git Mistakes

| Issue | Details |
|---|---|
| No branches | All 16 commits on `main` |
| No tags | No version tags despite semantic versioning in CHANGELOG |
| No `.github/` directory | No issue templates, PR templates, or GitHub Actions |
| Archive committed despite `.gitignore` | `.archive/` is gitignored but was readable during audit — may have been committed before the gitignore rule was added |

---

## 10. Documentation Mistakes

| Gap | Impact |
|---|---|
| No runbook for production incidents | When Gemini goes down, what do operators do? |
| No API versioning strategy documented | How do you deprecate webhook v1? |
| PRD is `Status: Draft` | Never finalized despite production deployment |
| No monitoring or alerting documentation | How do you know the pipeline is healthy? |
| Demo video and GIF referenced but not present | `demo/videos/` and `demo/screenshots/` are empty |
