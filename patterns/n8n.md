# 🔄 n8n Workflow Hardening & Integration Pattern

## Overview
This design pattern provides best practices for integrating n8n as an orchestration engine without falling into parameter extraction crashes, node version breakage, or unhandled pipeline failures.

## Key Learnings from LeadIQ-AI Audit

1. **Avoid Resource Locator Crashes:** Do NOT use `__rl: true` with `mode: "name"` on integration nodes (e.g. Google Sheets, Slack) when credentials may be missing or evaluated dynamically. Resource Locators trigger pre-execution API lookups during parameter extraction that crash the workflow thread. Use direct string mode with environment variable expressions (`={{ $env.VAR_NAME }}`).
2. **Environment Access:** Always set `N8N_BLOCK_ENV_ACCESS_IN_NODE=false` in the n8n container environment to allow Code nodes to safely access `$env.VAR_NAME`.
3. **Pin Node Versions:** Never rely on dynamic `latest` node upgrades. Use versioned workflows and validate schemas before pushing to production.

## Hardened Node Pattern (Code Node Input Validation)

```javascript
// n8n Code Node — Run Once for All Items
const items = $input.all();
const results = [];

for (const item of items) {
  const body = item.json.body ?? item.json;
  
  if (!body.email || !body.email.includes('@')) {
    throw new Error(JSON.stringify({
      status: 400,
      code: "INVALID_EMAIL",
      message: "Required field 'email' is missing or invalid."
    }));
  }
  
  results.push({
    json: {
      ...body,
      normalized_email: body.email.trim().toLowerCase(),
      processed_at: new Date().toISOString()
    }
  });
}

return results;
```
