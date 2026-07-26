# 📚 LESSONS LEARNED — Chronological Incident & Learning Log

**Source:** LeadIQ-AI development (July 17–22, 2026)

---

## Lesson 1: Design the AI Contract Before Writing Code

| Field | Detail |
|---|---|
| **Problem** | The AI prompt implementation (`node_04_build_prompt.js`) diverged from the documented contract (`prompts/lead_scoring.md`). The contract defines a system prompt + user template architecture; the implementation uses a single combined prompt. |
| **Root Cause** | Contract was written as a design spec. Implementation was done independently without a conformance test. |
| **Time Lost** | ~2 hours of confusion for anyone reading docs vs code |
| **Better Solution** | Write the contract first. Then implement it exactly. Add an automated test that validates the implementation matches the contract (e.g., hash the system prompt text and compare to a known-good hash). |
| **Future Prevention** | Add a CI step that extracts the prompt from code and compares it to the canonical contract. Any divergence fails the build. |

---

## Lesson 2: Understand n8n Node Internals Before Configuring

| Field | Detail |
|---|---|
| **Problem** | Google Sheets node crashed with `TypeError: Cannot read properties of undefined` because the Resource Locator mode attempted an API lookup during parameter extraction — before the node even executed. |
| **Root Cause** | The team didn't understand that n8n's Resource Locator (`__rl: true, mode: "name"`) performs pre-execution API calls. Without valid credentials, these calls crash silently at the parameter layer. |
| **Time Lost** | 4–8 hours across 4 commits (July 19) |
| **Better Solution** | Use direct string parameters with `typeVersion: 4.4` instead of Resource Locators. Always test integration nodes with real credentials in the n8n editor before committing. |
| **Future Prevention** | Rule: Never commit an n8n node configuration without testing it in the editor with real credentials first. |

---

## Lesson 3: Database-Level Deduplication Eliminates Race Conditions

| Field | Detail |
|---|---|
| **Problem** | Initial deduplication was done at the n8n workflow level using Google Sheets lookups. This was slow, unreliable, and couldn't handle concurrent requests. |
| **Root Cause** | Application-level checks can't serialize concurrent requests for the same email. Between the read and the write, another request could process the same lead. |
| **Time Lost** | ~4 hours refactoring from Sheets-based dedup to Supabase RPCs |
| **Better Solution** | The team correctly moved deduplication to PostgreSQL RPCs with advisory locks. This is the right approach and should be the standard from day 1. |
| **Future Prevention** | Rule: All concurrency-sensitive operations must use database-level serialization, not application-level checks. |

---

## Lesson 4: Don't Build Migration Tooling for Small Projects

| Field | Detail |
|---|---|
| **Problem** | The team built 3 custom JavaScript migration scripts (`build_workflow_json.js`, `build_workflow_v1_3.js`, `migrate_n8n_2308.js`) and 13 Python patch scripts to manage n8n workflow JSON migrations. |
| **Root Cause** | Over-engineering. The n8n workflow had ~50 nodes. Manual editing or n8n's import/export would have been faster. |
| **Time Lost** | 6–10 hours building and debugging migration tooling |
| **Better Solution** | Use n8n's built-in import/export. Make workflow changes directly in the n8n editor. Export the JSON. Commit it. Done. |
| **Future Prevention** | Rule: Don't automate a task until you've done it manually at least 3 times. If the project has < 100 commits, migration tooling is overkill. |

---

## Lesson 5: Secrets Must Be Blocked by Tooling, Not Discipline

| Field | Detail |
|---|---|
| **Problem** | The `.env` file contains real API keys (Gemini, Supabase). Despite `.gitignore` listing `.env`, the file was accessible in the working directory. |
| **Root Cause** | Reliance on human discipline (remembering not to commit `.env`) instead of automated enforcement (pre-commit hooks). |
| **Time Lost** | 0 hours (wasn't caught until audit), but the blast radius of a key leak is unbounded |
| **Better Solution** | Install `gitleaks` or `git-secrets` as a pre-commit hook. Add a CI step that scans for secrets. Use a secrets manager for production. |
| **Future Prevention** | Rule: Install secret scanning hooks BEFORE the first commit. No exceptions. |

---

## Lesson 6: Test with Real Credentials Early

| Field | Detail |
|---|---|
| **Problem** | Multiple integration nodes (Google Sheets, Slack, Gmail) were configured without real credentials. Failures were only discovered when running the full pipeline. |
| **Root Cause** | Development workflow assumed credentials could be added later. But n8n nodes behave differently with and without credentials. |
| **Time Lost** | 4–6 hours of debugging credential-related failures |
| **Better Solution** | Set up all credentials (even test/dev credentials) before building the pipeline. Test each node individually in the n8n editor. |
| **Future Prevention** | Rule: "First Day Credential Setup" — all third-party credentials must be configured and tested before pipeline construction begins. |

---

## Lesson 7: CI/CD is Not Optional, Even for Solo Projects

| Field | Detail |
|---|---|
| **Problem** | All 16 commits were pushed directly to `main` with no CI/CD. 4 consecutive fix commits could have been caught by automated tests. |
| **Root Cause** | Solo developer velocity prioritized over process. "I'll add CI later." |
| **Time Lost** | 4–8 hours of manual testing and debugging that CI would have caught |
| **Better Solution** | Set up GitHub Actions on day 1 with a basic test step. Even `node tests/run_tests.js` would catch regressions. |
| **Future Prevention** | Rule: The FIRST commit to any repository must include a CI workflow file. |

---

## Lesson 8: Placeholder Features Should Be Removed, Not Committed

| Field | Detail |
|---|---|
| **Problem** | `prompts/email_reply.md` is a placeholder with `[PROMPT CONTENT WILL BE ADDED IN M2]`. It was committed and never completed. |
| **Root Cause** | Feature was planned for a future milestone. The placeholder was committed to show intent. |
| **Time Lost** | Minimal, but it creates misleading documentation |
| **Better Solution** | Don't commit placeholders. Either implement the feature or document it as "planned" in the roadmap. |
| **Future Prevention** | Rule: Every committed file must be functional. Use GitHub Issues or roadmap docs for planned features. |

---

## Lesson 9: Archive Debugging Artifacts Immediately

| Field | Detail |
|---|---|
| **Problem** | 27 JSON snapshot files, 13 one-off patch scripts, and 6 debugging scripts accumulated during development. They were eventually archived but cluttered the repo during development. |
| **Root Cause** | Debugging by exporting and inspecting JSON files. No structured debugging methodology. |
| **Time Lost** | ~2 hours of cleanup during the hygiene phase |
| **Better Solution** | Use n8n's execution history for debugging. If you must export files, put them in a `.debug/` directory that's gitignored from the start. |
| **Future Prevention** | Rule: Add `.debug/` and `.scratch/` to `.gitignore` before the first commit. Never commit debugging artifacts. |

---

## Lesson 10: Version Tags Should Match CHANGELOG Entries

| Field | Detail |
|---|---|
| **Problem** | CHANGELOG.md documents versions 1.0.0 and 1.3.0, but no Git tags exist for any version. |
| **Root Cause** | Changelog was written retroactively. Git tagging wasn't part of the workflow. |
| **Time Lost** | 0 hours, but makes it impossible to checkout a specific version |
| **Better Solution** | Tag every release with `git tag -a v1.0.0 -m "Initial release"`. |
| **Future Prevention** | Rule: Every CHANGELOG entry must have a corresponding Git tag. Add tagging to the release checklist. |

---

## Lesson 11: Monitor What You Build

| Field | Detail |
|---|---|
| **Problem** | TEST_RESULTS.md explicitly states "Execution Latency: Not measured", "System Throughput: Not measured", "Reliability / SLA: Not measured". |
| **Root Cause** | Monitoring was treated as a future enhancement rather than a core requirement. |
| **Time Lost** | Unknown — performance problems may exist but are invisible |
| **Better Solution** | Add timing instrumentation from day 1. Log `start_time` and `end_time` for every pipeline stage. |
| **Future Prevention** | Rule: The Definition of Done includes "metrics are collected and visible." |

---

## Lesson 12: Documentation-to-Code Ratio Can Be Too High

| Field | Detail |
|---|---|
| **Problem** | The project has 14 docs, 10 portfolio documents, 4 business documents, a 635-line README, and extensive inline comments — but only ~16 code commits. The documentation is excellent but may represent over-investment. |
| **Root Cause** | Portfolio/showcase focus. The project was partly built to demonstrate skills. |
| **Time Lost** | ~15–20 hours on documentation that could have been spent on CI/CD, testing, or the missing email reply feature |
| **Better Solution** | Balance documentation with implementation. Write essential docs (README, API, Architecture, SETUP) first. Add portfolio materials after the product is feature-complete. |
| **Future Prevention** | Rule: Ratio of docs-to-code should be roughly 20–30% of total effort. If docs exceed 40%, check if feature work is being deferred. |
