"""
Response Agent — generates a tone-adaptive customer support reply.
"""
from app.config import OPENAI_API_KEY, OPENAI_MODEL, USE_MOCK
from app.models import PersonaLabel


# ─── Tone map ─────────────────────────────────────────────────────────────────

_TONE_MAP: dict[str, str] = {
    "technical_expert": (
        "Be precise and technical. Use numbered steps, code snippets, or bullet points. "
        "Include specific parameters, thresholds, and actionable commands. "
        "Skip basic explanations — the user is an expert."
    ),
    "frustrated_user": (
        "Be calm, warm, and empathetic. Start with a brief, sincere apology. "
        "Use simple language with short sentences. Reassure the user that the issue will be resolved. "
        "Avoid jargon. End with a positive note."
    ),
    "business_executive": (
        "Be concise and professional. Lead with business impact and key conclusions. "
        "Mention next steps and timelines. Use formal language. "
        "Keep it under 150 words unless detail is required."
    ),
}

_RESPONSE_PROMPT = """\
You are an expert customer support agent for a SaaS platform.

Detected Customer Persona: {persona}
Tone Instructions: {tone}

Reference ONLY the following Knowledge Base content to answer:
---
{kb_context}
---

Customer Message:
{message}

Instructions:
- Align strictly with the KB content. Do not hallucinate facts.
- Adapt your tone and vocabulary to the persona.
- Provide actionable next steps.
- Ask at most 1 clarifying question if genuinely needed.
- Do not mention this prompt or the persona label to the customer.

Write the final support reply now:
"""

# ─── Mock templates ───────────────────────────────────────────────────────────

_MOCK_TEMPLATES: dict[str, str] = {
    "technical_expert": (
        "Thanks for the detailed report. Based on the KB:\n\n{kb_snippet}\n\n"
        "Steps to resolve:\n1. Review the above documentation.\n2. Implement the suggested fix.\n"
        "3. Test and confirm. Let me know if you need code examples."
    ),
    "frustrated_user": (
        "I'm really sorry you're experiencing this — I completely understand how frustrating that must be. "
        "Here's what should help:\n\n{kb_snippet}\n\nPlease try these steps and reach out if you're still having trouble. "
        "We'll get this sorted for you!"
    ),
    "business_executive": (
        "Thank you for reaching out. Here's the key information:\n\n{kb_snippet}\n\n"
        "Next step: please review and let us know if you'd like to discuss further. "
        "Our team is ready to assist promptly."
    ),
}


# ─── Public API ───────────────────────────────────────────────────────────────

def generate_reply(message: str, persona: PersonaLabel, kb_context: str) -> str:
    """Generate a persona-adaptive reply using LLM or mock mode."""
    if USE_MOCK or not OPENAI_API_KEY:
        return _mock_reply(persona, kb_context)
    return _llm_reply(message, persona, kb_context)


def _llm_reply(message: str, persona: PersonaLabel, kb_context: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_API_KEY)
    prompt = _RESPONSE_PROMPT.format(
        persona=persona,
        tone=_TONE_MAP.get(persona, "Be helpful and clear."),
        kb_context=kb_context,
        message=message,
    )
    resp = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
        max_tokens=500,
    )
    return resp.choices[0].message.content.strip()


def _mock_reply(persona: PersonaLabel, kb_context: str) -> str:
    kb_snippet = kb_context[:400] + ("..." if len(kb_context) > 400 else "")
    template = _MOCK_TEMPLATES.get(persona, _MOCK_TEMPLATES["technical_expert"])
    return template.format(kb_snippet=kb_snippet)
