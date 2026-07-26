# 🤖 Autonomous AI Agent & Tool-Use Pattern

## Overview
This design pattern provides an autonomous execution loop for AI agents that interact with external tools, parse inputs safely, manage context windows, and prevent infinite loops.

```
[User Request] ──> [Agent Loop] ──> [Prompt Context Builder]
                         │
                         ├──> [Call LLM]
                         │       │
                         │       ├── (Tool Call Decision) ──> [Execute Tool] ──┐
                         │       │                                             │
                         │       └── (Final Response) ─────────────────────────┼──> [Return]
                         │                                                     │
                         └───────────────── (Append Tool Result) ──────────────┘
```

## Production Guidelines

1. **State Machine Scoping:** Limit agents to a maximum step budget (e.g., `max_iterations = 10`) to prevent runaway API billing.
2. **Deterministic Output:** Instruct the LLM to yield strict JSON payloads specifying `tool_name`, `parameters`, and `reasoning`.
3. **Execution Guardrails:** Validate parameters before calling backend tools. Never pass unsanitized LLM output directly into shell or SQL engines.

## Code Blueprint

```python
from typing import List, Dict, Any
import json

class AgentLoop:
    def __init__(self, llm_client, tools: Dict[str, Any], max_steps: int = 10):
        self.llm = llm_client
        self.tools = tools
        self.max_steps = max_steps

    async def execute(self, goal: str) -> Dict[str, Any]:
        history: List[Dict[str, str]] = [{"role": "user", "content": goal}]
        
        for step in range(self.max_steps):
            response = await self.llm.generate_decision(history)
            
            if response.get("action") == "complete":
                return {"status": "success", "result": response.get("result")}
            
            tool_name = response.get("tool_name")
            params = response.get("parameters", {})
            
            if tool_name not in self.tools:
                history.append({"role": "system", "content": f"Error: Tool '{tool_name}' not available."})
                continue
                
            # Execute tool safely
            try:
                tool_output = await self.tools[tool_name].run(**params)
                history.append({"role": "tool", "name": tool_name, "content": json.dumps(tool_output)})
            except Exception as e:
                history.append({"role": "system", "content": f"Tool execution failed: {str(e)}"})
                
        return {"status": "failed", "reason": "Exceeded maximum execution steps"}
```
