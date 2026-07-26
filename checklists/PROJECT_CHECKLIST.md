# ✅ PROJECT CHECKLIST — Mandatory Pre-Development Verification

**Purpose:** This checklist MUST be completed BEFORE writing any code.  
**Rule:** No code is written until every section is reviewed and signed off.

---

## 1. Requirements

- [ ] Problem statement is written in plain language (1 page max)
- [ ] Target users are identified with their needs
- [ ] Success metrics (KPIs) are defined with baseline and target values
- [ ] Functional requirements are listed with priority levels (P0/P1/P2)
- [ ] Non-functional requirements are documented (performance, security, reliability)
- [ ] Out-of-scope items are explicitly listed
- [ ] Open questions are documented with owners and deadlines
- [ ] Stakeholders have reviewed and approved the requirements

**Deliverable:** Product Requirements Document (PRD)  
**Time Budget:** 4–8 hours  
**Why:** Prevents building the wrong thing. Every hour of requirements work saves 10 hours of rework.

---

## 2. Scope

- [ ] MVP scope is defined (what ships in v1.0)
- [ ] Future scope is listed separately (v2.0 and beyond)
- [ ] Scope is limited to what can ship in 2–4 weeks
- [ ] No feature is added without a corresponding user story
- [ ] Cut features are documented (not deleted) for future reference
- [ ] Team has agreement on scope — no implicit assumptions

**Deliverable:** Scope Matrix (In/Out table)  
**Time Budget:** 2 hours  
**Why:** Scope creep is the #1 cause of project delays. The LeadIQ project scoped well but left some features half-implemented (email reply prompt).

---

## 3. Architecture

- [ ] System architecture diagram is drawn (boxes and arrows)
- [ ] Data flow diagram shows how data moves through the system
- [ ] Each component's responsibility is documented
- [ ] Integration points with external services are listed
- [ ] Error handling strategy is designed (retry, circuit breaker, fallback)
- [ ] Concurrency model is defined (locks, queues, idempotency)
- [ ] Architecture Decision Records (ADRs) are written for major choices
- [ ] Scalability limits are identified (what breaks at 10x, 100x scale)

**Deliverable:** Architecture Document + ADRs  
**Time Budget:** 4–6 hours  
**Why:** Architecture mistakes are 10x more expensive to fix after launch than before.

---

## 4. Database Schema

- [ ] Entity-Relationship Diagram (ERD) is drawn
- [ ] All tables are defined with column names, types, and constraints
- [ ] Primary keys and foreign keys are specified
- [ ] Indexes are planned for all query patterns
- [ ] State machines are documented (what transitions are legal)
- [ ] Migration files are written and tested
- [ ] Data retention policy is defined (how long is data kept)
- [ ] Seed data script exists for development

**Deliverable:** Database Design Document + Migration Files  
**Time Budget:** 4 hours  
**Why:** Schema changes after launch require migrations, data backfills, and downtime. LeadIQ's schema was well-designed; this is a strength to replicate.

---

## 5. API Contracts

- [ ] All API endpoints are documented (method, path, auth, body, response)
- [ ] Request schemas are defined (required/optional fields, types, validation)
- [ ] Response schemas are defined (success and error envelopes)
- [ ] HTTP status codes are chosen for each scenario
- [ ] Rate limiting strategy is documented
- [ ] Authentication method is chosen (API key, JWT, OAuth2)
- [ ] Webhook signature verification is planned
- [ ] API versioning strategy is decided (URL, header, or parameter)

**Deliverable:** API Specification (OpenAPI or Markdown)  
**Time Budget:** 4 hours  
**Why:** API contracts enable frontend and backend development in parallel.

---

## 6. Folder Structure

- [ ] Project folder structure is designed and documented
- [ ] Every directory has a clear purpose
- [ ] No business logic in the root directory
- [ ] Test files are separated from source files
- [ ] Configuration is in its own directory
- [ ] Documentation has its own directory
- [ ] Scripts are in their own directory

**Deliverable:** Folder Structure Diagram  
**Time Budget:** 1 hour  
**Why:** Consistent structure reduces cognitive load. New team members onboard faster.

---

## 7. Wireframes

- [ ] Key user flows are sketched (even for headless/API projects: data flow diagrams)
- [ ] Error states are sketched
- [ ] Loading states are sketched
- [ ] Edge cases are identified (empty data, long text, missing fields)

**Deliverable:** Low-fidelity wireframes or flow diagrams  
**Time Budget:** 2 hours  
**Why:** Visualizing the system before building it catches design issues early.

---

## 8. Risk Analysis

- [ ] Technical risks are identified (unfamiliar technologies, complex integrations)
- [ ] External dependencies are listed (third-party APIs, SaaS services)
- [ ] Single points of failure are identified
- [ ] Rate limits of external services are documented
- [ ] Cost risks are estimated (API costs, hosting costs)
- [ ] Security risks are identified (data exposure, credential management)
- [ ] Mitigation strategies are documented for each risk

**Deliverable:** Risk Matrix (Risk × Impact × Probability)  
**Time Budget:** 2 hours  
**Why:** Unknown risks become emergencies. Known risks become manageable tasks.

---

## 9. Technology Selection

- [ ] Every technology choice has a documented rationale
- [ ] Alternatives were considered for each major choice
- [ ] Team has experience with chosen technologies (or has planned ramp-up time)
- [ ] License compatibility is verified
- [ ] Community support / documentation quality is assessed
- [ ] Vendor lock-in implications are understood
- [ ] Cost projections are estimated for 6 and 12 months

**Deliverable:** Technology Selection ADRs  
**Time Budget:** 2 hours  
**Why:** Wrong technology choices are expensive to reverse. LeadIQ's tech choices (n8n, Supabase, Gemini) were well-reasoned.

---

## 10. Documentation Plan

- [ ] README template is created
- [ ] Architecture document location is established
- [ ] API documentation strategy is chosen (OpenAPI, Markdown, Postman)
- [ ] Decision records will be written for each major choice
- [ ] Operational runbooks will be written for production services
- [ ] CHANGELOG convention is chosen (Keep a Changelog)
- [ ] CONTRIBUTING guide is planned

**Deliverable:** Documentation Outline  
**Time Budget:** 1 hour  
**Why:** Documentation written concurrently with code is 5x more accurate than documentation written after.

---

## 11. Milestones

- [ ] Project is divided into 1–2 week milestones
- [ ] Each milestone has clear deliverables
- [ ] Each milestone has acceptance criteria
- [ ] Dependencies between milestones are identified
- [ ] Buffer time is included (add 30% to estimates)
- [ ] Demo/review is scheduled at the end of each milestone

**Deliverable:** Milestone Schedule  
**Time Budget:** 1 hour  
**Why:** Milestones create checkpoints. Without them, projects drift.

---

## 12. Testing Plan

- [ ] Testing strategy is defined (unit, integration, E2E)
- [ ] Test data fixtures are planned
- [ ] CI/CD pipeline will run tests automatically
- [ ] Database tests are planned (pgTAP or equivalent)
- [ ] AI/prompt tests are planned (fixture-based validation)
- [ ] Performance testing approach is chosen
- [ ] Security testing approach is chosen

**Deliverable:** Testing Strategy Document  
**Time Budget:** 2 hours  
**Why:** Testing is not optional. Untested code is broken code waiting to be discovered.

---

## 13. Deployment Plan

- [ ] Hosting environment is chosen (cloud provider, region)
- [ ] CI/CD pipeline is designed
- [ ] Deployment process is documented (step-by-step)
- [ ] Rollback process is documented
- [ ] Environment variables are listed with descriptions
- [ ] Health check endpoints are planned
- [ ] Monitoring and alerting tools are chosen
- [ ] Backup strategy is defined
- [ ] SSL/TLS certificates are planned

**Deliverable:** Deployment Plan  
**Time Budget:** 2 hours  
**Why:** "It works on my machine" is not a deployment strategy.

---

## Final Sign-Off

| Section | Reviewer | Date | Status |
|---|---|---|---|
| Requirements | | | ☐ |
| Scope | | | ☐ |
| Architecture | | | ☐ |
| Database Schema | | | ☐ |
| API Contracts | | | ☐ |
| Folder Structure | | | ☐ |
| Wireframes | | | ☐ |
| Risk Analysis | | | ☐ |
| Technology Selection | | | ☐ |
| Documentation Plan | | | ☐ |
| Milestones | | | ☐ |
| Testing Plan | | | ☐ |
| Deployment Plan | | | ☐ |

**Total Pre-Development Time Budget:** ~30–40 hours  
**Estimated Time Saved During Development:** 80–120 hours  
**Net ROI:** 2–3x time investment returned in faster, cleaner development
