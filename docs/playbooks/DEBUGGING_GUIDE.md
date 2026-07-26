# 🐛 DEBUGGING GUIDE — Complete Debugging Playbook

**Purpose:** Step-by-step debugging methodology for every component in the AI SaaS stack.  
**Philosophy:** Debugging is a systematic process, not guesswork. Follow the flow: **Observe → Hypothesize → Test → Fix → Verify**.

---

## Universal Debugging Framework

### The 5-Step Method

```
1. REPRODUCE  → Can you make the bug happen consistently?
2. ISOLATE    → Which component is failing? (Narrow the blast radius)
3. INSPECT    → What does the data look like at the failure point?
4. FIX        → Make the minimum change to resolve the issue
5. VERIFY     → Confirm the fix AND confirm nothing else broke
```

### Information to Collect BEFORE Debugging

| Data Point | Where to Find It |
|---|---|
| Error message (exact text) | Logs, console, API response |
| Timestamp of failure | Log timestamps |
| Correlation/request ID | API response headers, logs |
| Input data that triggered failure | Request logs, n8n execution history |
| Environment (dev/staging/prod) | Environment config |
| Recent changes (last 3 commits) | `git log -3` |

---

## Backend Debugging (FastAPI / Python)

### Common Issues

| Symptom | Likely Cause | Diagnostic Steps |
|---|---|---|
| 500 Internal Server Error | Unhandled exception | Check server logs, look for traceback |
| Slow responses (>3s) | Database query or external API | Add timing instrumentation |
| Connection refused | Service not running or wrong port | Check `docker ps`, verify port mapping |
| Import errors | Missing dependency | Check `requirements.txt`, run `pip install -r requirements.txt` |
| Environment variable undefined | Missing from `.env` or not loaded | Print `os.environ.keys()`, check `python-dotenv` loading |

### Debugging Commands

```bash
# Check if service is running
docker compose ps

# View real-time logs
docker compose logs -f --tail 100 [service_name]

# Test API endpoint directly
curl -v http://localhost:8000/health

# Interactive Python debugger
python -m pdb script.py

# Profile slow code
python -m cProfile -o profile.out script.py
```

---

## Frontend Debugging (React / Next.js)

### Common Issues

| Symptom | Likely Cause | Diagnostic Steps |
|---|---|---|
| Blank white screen | JavaScript error | Open browser DevTools → Console tab |
| Hydration mismatch | Server/client HTML mismatch | Check for `useEffect`-dependent rendering |
| API call fails | CORS or network issue | DevTools → Network tab, check response |
| Stale data | Missing cache invalidation | Check React Query cache settings |
| Environment variable undefined | Missing `NEXT_PUBLIC_` prefix | Only `NEXT_PUBLIC_*` vars are available client-side |

### Debugging Tools

```bash
# Next.js development with verbose logging
DEBUG=* npm run dev

# Check build for errors
npm run build

# Analyze bundle size
npx @next/bundle-analyzer
```

---

## Docker Debugging

### Common Issues

| Symptom | Likely Cause | Fix |
|---|---|---|
| Container exits immediately | Startup crash | `docker logs [container]` |
| Port already in use | Another process on same port | `netstat -tlnp \| grep [port]` or stop conflicting process |
| Cannot reach host services | Docker networking | Use `host.docker.internal` (Docker Desktop) |
| Volume data missing | Volume not mounted or wrong path | Check `docker inspect [container]` |
| Permission denied | Container running as wrong user | Check USER directive in Dockerfile |
| Build cache stale | Cached layers have old dependencies | `docker compose build --no-cache` |

### Debugging Commands

```bash
# View container logs
docker logs --tail 200 -f [container_name]

# Exec into running container
docker exec -it [container_name] /bin/sh

# Inspect container configuration
docker inspect [container_name]

# Check container resource usage
docker stats

# Check network connectivity from inside container
docker exec -it [container] ping host.docker.internal

# View environment variables in container
docker exec [container] env

# Rebuild and recreate
docker compose up -d --build --force-recreate
```

---

## n8n Debugging

### Common Issues

| Symptom | Likely Cause | Fix |
|---|---|---|
| Webhook returns 404 | Workflow not active OR wrong path | Activate workflow; check webhook URL matches |
| Code node error | JavaScript syntax or runtime error | Check n8n execution log, click failed node |
| Environment variable undefined | `N8N_BLOCK_ENV_ACCESS_IN_NODE` not set | Set to `false` in docker-compose.yml, recreate container |
| Google Sheets node crashes silently | Resource Locator mode without credentials | Use direct string parameters with `{{ $env.VAR }}` |
| Merge node receives undefined | Upstream node crashed during parameter extraction | Check upstream node for credential/config errors |
| Execution hangs | External API timeout | Set timeout on HTTP Request nodes |

### Debugging Workflow

```
1. Go to n8n → Executions tab
2. Find the failed execution
3. Click on the FIRST red (failed) node
4. Inspect the Input Data and Output Data panels
5. Check the Error panel for the exact error message
6. If Code node: look at the line number in the error
7. If HTTP Request node: check the response status and body
8. If integration node: verify credentials are configured
```

### n8n Environment Debugging

```powershell
# Check what env vars n8n sees
docker exec n8n env | Select-String 'SUPABASE|LLM_|GOOGLE_SHEETS|SLACK|GMAIL'

# Force n8n to reload environment
docker compose up -d --force-recreate

# Export workflow for inspection
docker exec n8n n8n export:workflow --id=1 --output=/tmp/workflow.json
```

---

## Supabase Debugging

### Common Issues

| Symptom | Likely Cause | Fix |
|---|---|---|
| RPC returns 401/403 | Wrong key (anon vs service_role) | Use `service_role` key for server-to-server calls |
| Function not found (404) | Function not created or wrong schema | Run `supabase db reset` to apply migrations |
| RPC argument error | Mismatched parameter names | Check function signature matches call |
| Connection refused from Docker | Wrong URL | Use `host.docker.internal:54321` from Docker container |
| Slow queries | Missing indexes | Use `EXPLAIN ANALYZE` on the query |
| Constraint violation | Data doesn't match CHECK constraint | Inspect the failing constraint |

### Debugging Commands

```bash
# Check Supabase status
supabase status

# Reset database (reapply migrations)
supabase db reset

# Run database tests
supabase db test

# Connect to database directly
psql $(supabase status -o env | grep DATABASE_URL | cut -d= -f2)

# Check function exists
SELECT proname, prosrc FROM pg_proc WHERE proname LIKE '%lead%';

# Check table data
SELECT * FROM leads ORDER BY created_at DESC LIMIT 5;

# Check reservation state
SELECT * FROM lead_reservations WHERE email_normalized = 'test@example.com';
```

---

## Claude / Gemini / OpenAI API Debugging

### Common Issues

| Symptom | Likely Cause | Fix |
|---|---|---|
| 401 Unauthorized | Invalid or expired API key | Regenerate key; check env var is correct |
| 429 Rate Limited | Too many requests | Implement exponential backoff |
| 500 Server Error | Provider outage | Check status page; implement fallback model |
| Malformed JSON response | LLM wrapped JSON in markdown | Strip markdown code fences before parsing |
| Inconsistent scoring | Temperature too high | Set temperature to 0.1–0.3 for deterministic tasks |
| Response too long | No max_tokens limit | Set `maxOutputTokens` explicitly |
| Empty response | Input too long or content filtered | Check for content safety flags in response |

### Debugging Workflow

```
1. Log the FULL prompt being sent (system + user)
2. Log the FULL raw response from the API
3. Check the response status code
4. Check for content safety flags in the response
5. Try the same prompt in the provider's playground
6. Compare playground output with API output
7. If different: check API parameters (temperature, max_tokens)
```

### Test API Connection

```bash
# Test Gemini connectivity
curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=$LLM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"Say hello in JSON: {\"greeting\": \"...\"}"}]}]}'
```

---

## Network Debugging

| Symptom | Likely Cause | Diagnostic |
|---|---|---|
| Connection refused | Service not listening | `netstat -tlnp` or `ss -tlnp` |
| Connection timeout | Firewall or wrong address | `curl -v --connect-timeout 5 http://target` |
| DNS resolution failure | Wrong hostname | `nslookup hostname` or `dig hostname` |
| SSL errors | Certificate expired or self-signed | `openssl s_client -connect host:443` |
| CORS errors | Missing CORS headers | Check API response headers in browser DevTools |

---

## Authentication / Authorization Debugging

| Symptom | Likely Cause | Fix |
|---|---|---|
| 401 on every request | Token missing or expired | Check Authorization header format |
| 403 after successful login | User lacks required permissions | Check RBAC role assignments |
| OAuth callback fails | Redirect URI mismatch | Match EXACTLY what's configured in the OAuth provider |
| JWT decode failure | Wrong signing key | Verify JWT_SECRET matches between services |
| Token expired immediately | Clock skew between services | Sync system clocks (NTP) |

---

## Database Performance Debugging

```sql
-- Find slow queries
SELECT query, calls, mean_exec_time, total_exec_time
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 10;

-- Check table sizes
SELECT relname, pg_size_pretty(pg_total_relation_size(relid))
FROM pg_stat_user_tables
ORDER BY pg_total_relation_size(relid) DESC;

-- Check index usage
SELECT indexrelname, idx_scan, idx_tup_read
FROM pg_stat_user_indexes
ORDER BY idx_scan ASC;

-- Analyze a specific query
EXPLAIN (ANALYZE, BUFFERS, TIMING) SELECT ... ;

-- Check for lock contention
SELECT * FROM pg_locks WHERE NOT granted;
```

---

## Memory / CPU Debugging

```bash
# Container resource usage
docker stats

# System memory
free -h  # Linux
Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 10  # Windows

# CPU profiling (Python)
python -m cProfile -o output.prof script.py
python -c "import pstats; p=pstats.Stats('output.prof'); p.sort_stats('cumulative'); p.print_stats(20)"

# Node.js heap snapshot
node --inspect script.js  # Then connect Chrome DevTools
```

---

## Retry Logic Debugging

| Issue | Cause | Fix |
|---|---|---|
| Infinite retry loop | No max retry limit | Set max retries (typically 3–5) |
| Retry too fast | No backoff | Implement exponential backoff: `delay = base * 2^attempt` |
| Retrying non-retryable errors | Not checking error type | Only retry on 429, 500, 502, 503, 504 |
| Duplicate side effects on retry | No idempotency | Use idempotency keys for all mutations |

### Retry Formula

```
delay = min(base_delay * 2^attempt + random_jitter, max_delay)

Example:
  Attempt 1: 1s + jitter
  Attempt 2: 2s + jitter
  Attempt 3: 4s + jitter
  Attempt 4: 8s + jitter (capped at max_delay)
```
