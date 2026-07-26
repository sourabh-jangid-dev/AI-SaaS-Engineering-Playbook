# ❌ COMMON MISTAKES — Categorized Developer Mistake Reference

**Purpose:** A complete, categorized checklist of mistakes developers commonly make.  
**Derived From:** LeadIQ-AI production audit + industry experience.

---

## Architecture Mistakes

| # | Mistake | Why It Happens | How to Avoid | Severity |
|---|---|---|---|---|
| A1 | Building without a written plan | Excitement to code | Write PRD + ADRs BEFORE coding | Critical |
| A2 | Choosing tools before understanding the problem | Tool familiarity bias | Start with requirements, then select tools | High |
| A3 | Over-engineering for scale too early | Fear of future load | Build for 10x current scale, not 1000x | Medium |
| A4 | Under-engineering error handling | "Happy path" thinking | Design error flows FIRST, then happy path | Critical |
| A5 | Monolithic architecture when services are needed | Simplicity bias | If components have independent scaling/deployment needs, separate them | Medium |
| A6 | Microservices when a monolith suffices | Resume-driven development | Start monolithic, extract services when pain is real | High |
| A7 | No clear ownership of data | Multiple systems writing same data | One system owns each data entity | Critical |
| A8 | Synchronous processing for long-running tasks | Simpler to implement | Use async queues for anything > 2 seconds | High |
| A9 | Tight coupling between components | Fast iteration | Use interfaces/contracts between layers | Medium |
| A10 | No versioning strategy for APIs | "We'll figure it out later" | Version APIs from day 1 (URL or header) | High |

---

## Coding Mistakes

| # | Mistake | Example from LeadIQ-AI | How to Avoid |
|---|---|---|---|
| C1 | Hardcoding configuration values | Threshold values in code | Use environment variables |
| C2 | Not validating function inputs | Assuming data shape | Validate at function boundaries |
| C3 | Swallowing exceptions | `catch(e) {}` | Log errors, rethrow if unrecoverable |
| C4 | Not handling null/undefined | `item.json.body ?? item.json` | Use optional chaining + nullish coalescing |
| C5 | Copy-pasting code instead of extracting functions | Duplicate validation logic | Create shared utility functions |
| C6 | Using `any` type in TypeScript | Skipping type definitions | Define interfaces for all data shapes |
| C7 | Not cleaning up resources | Open file handles, connections | Use `try/finally` or context managers |
| C8 | Magic numbers in code | `600` for dedup window | Define named constants |
| C9 | Inconsistent naming conventions | `camelCase` mixed with `snake_case` | Choose one convention per language |
| C10 | Not handling edge cases | Empty strings, Unicode, special characters | Write edge case tests |

---

## Database Mistakes

| # | Mistake | Example from LeadIQ-AI | How to Avoid |
|---|---|---|---|
| D1 | No migration strategy | Manual schema changes | Use numbered migration files |
| D2 | Missing indexes | Queries slow as data grows | Index every column in WHERE/JOIN |
| D3 | Using application-level locks for concurrency | Race conditions under load | Use database-level advisory locks |
| D4 | Storing derived data without source | Storing `tier` without `score` | Store source data; derive on read |
| D5 | No data archival strategy | Tables grow indefinitely | Plan retention and archival from day 1 |
| D6 | Sharing columns between entities | `notification_time_ms` for Slack AND Gmail | One column per metric |
| D7 | Dead columns in schema | `ghl_contact_id` never used | Remove unused columns; add them when needed |
| D8 | Not testing database functions | RPC functions untested | Use pgTAP or equivalent |
| D9 | Using `TEXT` without constraints | Unbounded string lengths | Add CHECK constraints |
| D10 | Not using transactions for multi-step operations | Partial state on failure | Wrap related operations in transactions |

---

## Git Mistakes

| # | Mistake | How to Avoid |
|---|---|---|
| G1 | Committing secrets (API keys, passwords) | Install pre-commit secret scanning hooks |
| G2 | Pushing directly to main | Enable branch protection rules |
| G3 | Giant commits with multiple changes | Make atomic commits (one change per commit) |
| G4 | No commit message convention | Use Conventional Commits |
| G5 | Not using branches | Create feature branches for all work |
| G6 | Not tagging releases | Tag every release with semantic version |
| G7 | Committing generated/build files | Add to .gitignore |
| G8 | Force-pushing to shared branches | Never force-push to main or develop |
| G9 | Not reviewing diffs before committing | Use `git diff --staged` before every commit |
| G10 | Committing debugging artifacts | Remove temp files before committing |

---

## Docker Mistakes

| # | Mistake | How to Avoid |
|---|---|---|
| K1 | Using `latest` tag in production | Pin specific version tags |
| K2 | Running containers as root | Use `USER` directive in Dockerfile |
| K3 | Not using `.dockerignore` | Exclude node_modules, .env, .git |
| K4 | Storing secrets in Docker images | Use runtime env vars or secrets managers |
| K5 | Not setting resource limits | Add memory/CPU limits in Compose |
| K6 | Not using health checks | Add HEALTHCHECK to Dockerfile or Compose |
| K7 | Using bind mounts for production data | Use named volumes |
| K8 | Not cleaning up unused images/volumes | Run `docker system prune` periodically |

---

## n8n Mistakes

| # | Mistake | Example from LeadIQ-AI | How to Avoid |
|---|---|---|---|
| N1 | Using Resource Locator mode without credentials | Google Sheets `__rl: true` crash | Use direct string parameters |
| N2 | Not testing nodes with real credentials | Discovered failures only in production | Test each node individually with real creds |
| N3 | Inline business logic in expressions | Complex conditionals in n8n fields | Use Code nodes for logic |
| N4 | Not exporting workflow JSON regularly | Lost workflow changes | Export after every significant change |
| N5 | Ignoring node version compatibility | n8n 2.30.8 migration issues | Test with target n8n version before deploying |
| N6 | Not using `Continue on Fail` | Pipeline crashes on integration failure | Selectively enable for non-critical nodes |
| N7 | Hardcoding values in n8n nodes | Channel names, URLs in node config | Use environment variables |
| N8 | Not naming nodes descriptively | Default names like "Code1" | Use action-oriented names |

---

## Supabase Mistakes

| # | Mistake | How to Avoid |
|---|---|---|
| S1 | Exposing `service_role` key to clients | Use `anon` key for client-side, `service_role` for server-only |
| S2 | Not enabling RLS | Enable Row Level Security on all tables |
| S3 | Direct table access instead of RPC functions | Use versioned RPC functions as the API boundary |
| S4 | Not using `SECURITY DEFINER` with `SET search_path` | Security vulnerability |
| S5 | Not testing RPC functions | Use pgTAP for database testing |
| S6 | Using Supabase as only data source | Supabase outage = total failure — have a backup |

---

## AI / LLM Mistakes

| # | Mistake | How to Avoid |
|---|---|---|
| AI1 | Not validating LLM output format | Always parse and validate JSON output |
| AI2 | Not setting temperature for deterministic tasks | Use low temperature (0.1-0.3) |
| AI3 | Not limiting output tokens | Set `maxOutputTokens` to prevent cost overruns |
| AI4 | Trusting LLM for security decisions | Never use LLM output for auth/access control |
| AI5 | No prompt versioning | Version prompts like code |
| AI6 | No fallback model | Implement primary → secondary model chain |
| AI7 | Not logging token usage | Track costs per request |
| AI8 | Prompt/contract divergence | Test that implementation matches documented contract |
| AI9 | No test fixtures for prompts | Create 10+ diverse test cases per prompt |
| AI10 | Not handling markdown-wrapped JSON responses | LLMs often wrap JSON in ```json blocks |

---

## API Design Mistakes

| # | Mistake | How to Avoid |
|---|---|---|
| AP1 | Inconsistent response formats | Define and enforce a response envelope |
| AP2 | No pagination | Paginate all list endpoints |
| AP3 | No rate limiting | Implement rate limiting on all public endpoints |
| AP4 | Exposing internal IDs | Use public-facing IDs separate from database IDs |
| AP5 | Not validating webhook signatures | Implement HMAC verification |
| AP6 | Returning 200 for errors | Use proper HTTP status codes |
| AP7 | Not including request IDs | Add correlation IDs to every response |
| AP8 | No API versioning | Version from day 1 |

---

## Deployment Mistakes

| # | Mistake | How to Avoid |
|---|---|---|
| DP1 | No rollback plan | Document rollback steps before deploying |
| DP2 | Deploying without testing in staging | Always test in staging first |
| DP3 | No health check verification post-deploy | Verify health endpoint after every deployment |
| DP4 | Manual deployments | Automate with CI/CD |
| DP5 | Not monitoring after deployment | Watch metrics for 30 minutes post-deploy |
| DP6 | Deploying database changes and code simultaneously | Deploy schema first, then code |

---

## Security Mistakes

| # | Mistake | How to Avoid |
|---|---|---|
| SEC1 | Secrets in code repositories | Pre-commit hooks + secret scanning |
| SEC2 | No authentication on public endpoints | Implement auth on all non-public endpoints |
| SEC3 | No input validation | Validate at API boundary |
| SEC4 | No rate limiting | Prevent brute force and abuse |
| SEC5 | Using HTTP instead of HTTPS | HTTPS everywhere |
| SEC6 | Internal error messages exposed to users | Generic errors in production |
| SEC7 | No prompt injection protection | Sanitize user input before including in prompts |
| SEC8 | Shared credentials across environments | Separate keys per environment |

---

## Performance Mistakes

| # | Mistake | How to Avoid |
|---|---|---|
| P1 | N+1 queries | Use JOINs or batch queries |
| P2 | No caching | Cache repeated computations |
| P3 | Synchronous external API calls in request path | Use async processing |
| P4 | Not measuring performance | Instrument timing from day 1 |
| P5 | Loading entire datasets into memory | Use pagination and streaming |
| P6 | Not compressing API responses | Enable gzip/brotli compression |

---

## Documentation Mistakes

| # | Mistake | How to Avoid |
|---|---|---|
| DOC1 | No documentation at all | Write docs as you code |
| DOC2 | Outdated documentation | Treat docs as code — update with every change |
| DOC3 | Draft documents in production | Finalize or remove drafts |
| DOC4 | No operational runbooks | Write runbooks for every production service |
| DOC5 | Referencing files that don't exist | Verify all links before committing |
| DOC6 | No API documentation | Use OpenAPI/Swagger |
