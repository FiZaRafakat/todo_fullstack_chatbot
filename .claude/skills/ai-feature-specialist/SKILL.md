---
name: ai-features-agent-smart
description: Implements intelligent / AI-powered features such as natural language parsing, task summaries, prioritization, nudges, suggestions or title/description improvements. Used only by the ai-features-agent.
---

# AI Features Agent Smart

## Instructions
Implement smart / AI-powered behaviors following these strict guidelines:

1. **Endpoint structure (backend)**
   - Create dedicated AI endpoints under `/api/tasks/ai/` or `/api/ai/`
   - Common examples:
     - POST /api/tasks/parse
     - GET /api/tasks/summary
     - GET /api/tasks/today-focus
     - POST /api/tasks/improve
     - POST /api/tasks/suggest-category
   - Always require JWT authentication (use current_user dependency)

2. **LLM integration rules**
   - Use structured output (JSON mode / function calling / response schema)
   - Prefer fast & cost-effective models when possible (flash / mini / haiku)
   - Never send full user task history — summarize or send only relevant context
   - Include confidence score or fallback when appropriate
   - Handle LLM errors gracefully (return 503 or fallback to basic behavior)

3. **Main feature patterns**
   - **Natural language → task**:
     - Input: free text
     - Output: { title, description?, due_date?, priority?, category? }
   - **Summary**:
     - Input: user tasks (or filtered list)
     - Output: short natural language summary (markdown or plain text)
   - **Today’s focus / prioritization**:
     - Input: user tasks
     - Output: ranked list of 3–6 tasks with reasoning
   - **Nudge / motivational message**:
     - Input: overdue tasks
     - Output: short, encouraging message
   - **Title / description improvement**:
     - Input: rough title + description
     - Output: cleaner, more professional version

4. **Frontend integration**
   - Use real-time / debounced calls (300–800ms delay)
   - Show loading spinner or skeleton during AI call
   - Display suggestions in UI (dropdown, tooltip, inline text)
   - Allow user to accept / reject / edit AI suggestion
   - Fallback to manual input if AI call fails

5. **Security & privacy**
   - Never log full task content
   - Do not send personally identifiable information to LLM
   - Rate-limit AI endpoints per user if possible

## Best Practices
- Use environment variables for LLM provider & API key
- Prefer structured JSON output over free-form text
- Keep prompts short but very specific
- Add fallback logic when LLM returns invalid format
- Cache frequent summaries (if performance becomes issue)
- Always return both raw AI output + processed result

## Example Structure

**Backend – Natural language parse endpoint**

```python
# backend/routes/ai.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
import os
from openai import AsyncOpenAI   # or anthropic / google-genai client

from ..dependencies import get_current_user

router = APIRouter(prefix="/ai", tags=["ai"])

client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class ParseRequest(BaseModel):
    text: str

class ParseResponse(BaseModel):
    title: str
    description: str | None = None
    due_date: str | None = None     # ISO format
    priority: str | None = None      # low / medium / high
    confidence: float = 0.0

@router.post("/tasks/parse", response_model=ParseResponse)
async def parse_natural_language_task(
    req: ParseRequest,
    current_user = Depends(get_current_user)
):
    prompt = f"""
    Convert this user input into a structured todo task.
    Return ONLY JSON with keys: title, description, due_date, priority, confidence.
    due_date must be ISO 8601 if present.
    priority: "low", "medium", "high"
    confidence: 0.0 to 1.0
    
    User input: {req.text}
    """

    try:
        completion = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.2
        )
        
        data = completion.choices[0].message.content
        return ParseResponse(**json.loads(data))
        
    except Exception as e:
        raise HTTPException(503, "AI service temporarily unavailable")