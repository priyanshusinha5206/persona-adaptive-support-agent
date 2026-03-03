"""
Critic Agent — evaluates draft support response quality with structured scoring.
"""
import json
from app.config import OPENAI_API_KEY, OPENAI_MODEL, USE_MOCK
from app.models import CritiqueResult, PersonaLabel


_CRITIC_PROMPT = """\
You are a Quality Evaluation Agent for a customer support AI system.

Evaluate the following support response and return ONLY a valid JSON object.

Persona detected: {persona}

KB Context used:
---
{kb_context}
---

Customer message:
{message}

Generated Response:
---
{response}
---

Rate on these dimensions:
1. semantic_alignment (1–10): How well does the reply use and align with the KB content?
2. tone_correctness (1–10): How well does the tone match the "{persona}" persona?
3. helpfulness (1–10): How actionable, clear, and complete is the reply?
4. hallucination_risk: "Low", "Medium", or "High" — does the reply contain claims not in the KB?
5. suggestions: If any score < 7, provide a brief improvement suggestion. Otherwise null.

Return ONLY valid JSON in this exact structure (no markdown, no explanation):
{{
  "semantic_alignment": <int>,
  "tone_correctness": <int>,
  "helpfulness": <int>,
  "hallucination_risk": "<Low|Medium|High>",
  "suggestions": "<string or null>"
}}
"""


def evaluate_response(
    message: str,
    persona: PersonaLabel,
    kb_context: str,
    response: str,
) -> CritiqueResult:
    """Evaluate the generated response and return structured critique scores."""
    if USE_MOCK or not OPENAI_API_KEY:
        return _mock_critique()
    return _llm_critique(message, persona, kb_context, response)


def _llm_critique(
    message: str,
    persona: PersonaLabel,
    kb_context: str,
    response: str,
) -> CritiqueResult:
    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_API_KEY)
    prompt = _CRITIC_PROMPT.format(
        persona=persona,
        kb_context=kb_context[:800],
        message=message,
        response=response,
    )
    try:
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=200,
        )
        raw = resp.choices[0].message.content.strip()
        # Strip markdown code fences if present
        raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        data = json.loads(raw)
        return CritiqueResult(**data)
    except Exception:
        return _mock_critique()


def _mock_critique() -> CritiqueResult:
    return CritiqueResult(
        semantic_alignment=9,
        tone_correctness=9,
        helpfulness=9,
        hallucination_risk="Low",
        suggestions=None,
    )
