# 📝 PROMPT LIBRARY — AI Prompt Templates & Engineering Guidelines

**Derived From:** LeadIQ-AI production prompts + audit recommendations

---

## 1. Prompts Extracted from LeadIQ-AI

### 1A. Lead Scoring System Prompt (Production — `prompts/lead_scoring.md` Section 1)

**Status:** ✅ Well-designed. Minor improvements recommended.

**Current prompt (good):**
```
You are an AI Sales Qualification Assistant for a B2B software company.
Your sole function is to evaluate inbound sales leads and classify them by quality and priority.

RULES:
- Analyze only the lead data provided to you. Never invent, assume, or infer information...
[Full prompt in prompts/lead_scoring.md]
```

**Improved version:**
```
You are a B2B sales lead qualification engine.

ROLE: Score inbound leads for urgency and intent.
CONSTRAINTS:
- Use ONLY data present in the lead. Do not infer or assume.
- Output ONLY a raw JSON object — no markdown, no explanations, no code fences.
- Never ask follow-up questions.

SCORING SIGNALS (high value → increase score):
• Explicit budget (e.g., "$50K allocated", "approved budget") → +20-30 points
• Specific timeline/deadline (e.g., "within 30 days") → +15-20 points
• Senior title (VP, Director, CTO, Founder, Head of) → +10-15 points
• Large team/company (50+ employees) → +10 points
• Clear pain point description → +10 points
• Demo/call request → +10 points
• Recent funding event → +10 points
• Multiple signals present → compound bonus

SCORING SIGNALS (low value → decrease score):
• No buying intent → -20 points
• Generic/vague inquiry → -15 points
• Academic/student context → -30 points
• Free email domain without company → -10 points
• Spam patterns (all-caps, excessive punctuation) → -40 points

PRIORITY DERIVATION (from score):
• Score 80-100: "HOT"
• Score 50-79: "WARM"
• Score 0-49: "COLD"

CATEGORY (independent of score):
• "Sales" — Purchase inquiry, demo request, pricing question
• "Support" — Existing customer seeking help
• "Partnership" — Reseller, integration, agency collaboration
• "Spam" — Promotional, suspicious, bot-like
• "General" — Research, information request, other

OUTPUT (exact JSON, nothing else):
{"priority":"<HOT|WARM|COLD>","score":<0-100>,"category":"<Sales|Support|Partnership|Spam|General>","reason":"<10-200 char explanation referencing actual lead data>"}
```

**Improvements made:**
1. Quantified scoring signals with point values (makes scoring more deterministic)
2. Reduced verbosity while maintaining completeness
3. Made output format more prominent (last section = highest attention in LLM context)
4. Removed redundant "do NOT" rules (consolidated into CONSTRAINTS block)

---

### 1B. Lead Scoring User Template (Production — `prompts/lead_scoring.md` Section 2)

**Current (good):**
```
Evaluate the following inbound sales lead and return your qualification assessment.

LEAD DATA:
Name:        {{name}}
Company:     {{company}}
Country:     {{country}}
Source:      {{source}}
Received At: {{received_at}}
Message:     {{message}}

Return only the JSON object as defined. No other output.
```

**Improved version:**
```
Score this lead:

Name: {{name}}
Company: {{company}}
Country: {{country}}
Source: {{source}}
Message: {{message}}

JSON only:
```

**Improvement rationale:** Shorter user prompts work better with well-defined system prompts. The original repeats instructions already in the system prompt. `received_at` was confirmed unused. Removing it saves tokens.

---

### 1C. Email Reply Prompt (Missing — `prompts/email_reply.md`)

**Current status:** Placeholder (`[PROMPT CONTENT WILL BE ADDED IN M2]`)

**Recommended implementation:**

```
SYSTEM PROMPT:
You are a professional sales team email assistant. Generate personalized follow-up emails for inbound leads based on their qualification tier.

RULES:
- Write in a professional, warm tone. Not salesy or pushy.
- Keep emails under 150 words.
- Reference specific details from the lead's message.
- Include a clear call-to-action appropriate for the tier.
- Output ONLY the JSON object — no other text.

TIER-SPECIFIC GUIDELINES:
HOT (score 80-100):
- Express enthusiasm and urgency
- Propose a specific meeting time (e.g., "this week")
- Mention their specific pain point from their message
- CTA: Book a call

WARM (score 50-79):
- Express interest
- Share a relevant resource or case study
- No meeting pressure
- CTA: Reply with questions or schedule at their convenience

COLD (score 0-49):
- Brief acknowledgment
- Provide self-service resources
- CTA: Visit documentation/resources page

OUTPUT FORMAT:
{"subject":"<email subject line>","body":"<email body in plain text>","cta":"<call to action text>"}
```

**User template:**
```
Generate a follow-up email for this lead:

Name: {{name}}
Company: {{company}}
Tier: {{tier}}
Score: {{score}}
Message: {{message}}
Reason: {{reason}}

JSON only:
```

---

## 2. Reusable Prompt Templates

### 2A. Generic JSON Extraction Prompt

```
SYSTEM:
Extract structured data from the provided text. Return ONLY a valid JSON object matching the specified schema. No other output.

USER:
Extract from this text: "{{input_text}}"

Schema: {{json_schema}}

JSON only:
```

---

### 2B. Content Classification Prompt

```
SYSTEM:
Classify the provided content into exactly one of the given categories. Return ONLY a JSON object with "category" and "confidence" fields.

Categories: {{categories}}

Rules:
- Choose the single best-fit category
- Confidence is a float from 0.0 to 1.0
- Output only raw JSON

USER:
Classify: "{{content}}"

{"category":"<string>","confidence":<float>}
```

---

### 2C. Summarization Prompt

```
SYSTEM:
Summarize text concisely. Keep the summary under {{max_words}} words. Focus on key facts, decisions, and action items. Output only the summary text — no formatting, no headers.

USER:
Summarize: {{text}}
```

---

### 2D. RAG Context Prompt

```
SYSTEM:
Answer the user's question using ONLY the provided context. If the context does not contain the answer, say "I don't have enough information to answer that question."

RULES:
- Use only the provided context. Do not use prior knowledge.
- Cite the source document when possible.
- If uncertain, say so explicitly.
- Keep answers concise and factual.

CONTEXT:
{{retrieved_documents}}

USER:
{{user_question}}
```

---

### 2E. Agent Decision Prompt

```
SYSTEM:
You are a task execution agent. Given a goal and available tools, determine the next action to take.

AVAILABLE TOOLS:
{{tool_descriptions}}

RULES:
- Choose exactly one tool per turn
- Provide all required parameters
- If the goal is already achieved, return {"action": "complete", "result": "..."}
- If no tool can help, return {"action": "fail", "reason": "..."}

OUTPUT:
{"action":"<tool_name|complete|fail>","parameters":{...},"reasoning":"<why this action>"}

USER:
Goal: {{goal}}
Current state: {{state}}
Previous actions: {{history}}
```

---

## 3. Prompt Engineering Guidelines

### Golden Rules

| Rule | Why | Example |
|---|---|---|
| Put output format LAST | LLMs pay most attention to the end | End with "JSON only:" |
| Be explicit about what NOT to do | Prevents common LLM behaviors | "No markdown, no code fences" |
| Use structured sections | Improves instruction following | RULES:, CONTEXT:, OUTPUT: |
| Include examples | Shows exact expected format | Example output JSON |
| Keep system prompts stable | Consistency across requests | Change user prompts, not system |
| Use lowercase for instructions | Saves tokens, no quality loss | "score this lead:" vs "SCORE THIS LEAD:" |
| Version all prompts | Track changes, enable rollback | Semantic versioning in frontmatter |

### Temperature Guide

| Task Type | Temperature | Why |
|---|---|---|
| Classification / Scoring | 0.1 – 0.3 | Deterministic, consistent output |
| Summarization | 0.3 – 0.5 | Slight variation is acceptable |
| Creative writing | 0.7 – 0.9 | Diversity desired |
| Code generation | 0.2 – 0.4 | Correctness over creativity |
| Brainstorming | 0.8 – 1.0 | Maximum diversity |

### Output Token Limits

| Output Type | Recommended Limit | Why |
|---|---|---|
| JSON classification | 128–256 tokens | Small, structured output |
| Short summary | 256–512 tokens | ~200 words max |
| Long summary | 512–1024 tokens | ~500 words max |
| Email generation | 256–512 tokens | Keep emails concise |
| Code generation | 1024–4096 tokens | Depends on task |

### Common Pitfalls

| Pitfall | Symptom | Fix |
|---|---|---|
| Prompt too long | High latency, high cost | Trim redundant instructions |
| Prompt too vague | Inconsistent output | Add explicit constraints and examples |
| No output format spec | LLM returns prose instead of JSON | Add "Return ONLY a JSON object" |
| Missing negative examples | LLM makes mistakes the prompt doesn't prevent | Add "Do NOT..." rules |
| Over-constraining | LLM returns empty or generic output | Relax constraints, allow some flexibility |

---

## 4. Prompt Testing Methodology

### Test Fixture Approach

1. Create 10+ diverse test inputs covering:
   - Happy path (typical input)
   - Edge cases (empty fields, very long text, Unicode)
   - Adversarial inputs (prompt injection attempts)
   - Each expected category/classification
   
2. Run each test input through the prompt
3. Validate output against expected schema
4. Check for consistency (run same input 3x, compare outputs)
5. Record results in a test log

### Prompt Regression Testing

```python
# Example prompt test
def test_lead_scoring_prompt():
    test_cases = load_test_fixtures("data/test-leads.json")
    for case in test_cases:
        result = call_llm(system_prompt, format_user_prompt(case))
        parsed = json.loads(result)
        
        assert parsed["priority"] in ["HOT", "WARM", "COLD"]
        assert 0 <= parsed["score"] <= 100
        assert parsed["category"] in ["Sales", "Support", "Partnership", "Spam", "General"]
        assert 10 <= len(parsed["reason"]) <= 200
        
        # Priority must match score
        if parsed["score"] >= 80:
            assert parsed["priority"] == "HOT"
        elif parsed["score"] >= 50:
            assert parsed["priority"] == "WARM"
        else:
            assert parsed["priority"] == "COLD"
```
