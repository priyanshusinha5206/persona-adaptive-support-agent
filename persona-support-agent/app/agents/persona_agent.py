"""
Persona Agent — classifies customer message into one of three personas.
"""
import re
from app.config import OPENAI_API_KEY, OPENAI_MODEL, USE_MOCK
from app.models import PersonaLabel


# ─── LLM-based detection ──────────────────────────────────────────────────────

_PERSONA_PROMPT = """\
You are a Persona Classification Agent for a customer support system.

Classify the customer into exactly ONE of the following personas:
1. technical_expert   – Uses technical language, error codes, logs, APIs, SDKs.
2. frustrated_user    – Emotional tone, urgency, complaints, anger, exclamations.
3. business_executive – Strategic focus: SLA, pricing, ROI, enterprise, timeline.

Rules:
- Output ONLY the label (e.g. technical_expert).
- Do not explain. Do not add punctuation.
- If uncertain, choose the closest match.

Customer message:
{message}
"""


def detect_persona(message: str) -> PersonaLabel:
    """Return a PersonaLabel for the given customer message."""
    if USE_MOCK or not OPENAI_API_KEY:
        return _mock_detect(message)
    return _llm_detect(message)


def _llm_detect(message: str) -> PersonaLabel:
    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_API_KEY)
    resp = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": _PERSONA_PROMPT.format(message=message)}],
        temperature=0,
        max_tokens=20,
    )
    raw = resp.choices[0].message.content.strip().lower()
    raw = re.sub(r"[^a-z_]", "", raw)
    if raw in ("technical_expert", "frustrated_user", "business_executive"):
        return raw  # type: ignore[return-value]
    return _mock_detect(message)  # fallback if LLM returns junk


def _mock_detect(message: str) -> PersonaLabel:
    """Rule-based persona detection (no API key needed)."""
    msg = message.lower()
    # Technical indicators
    tech_words = {"api", "429", "error", "endpoint", "sdk", "code", "logs", "http",
                  "status", "request", "response", "token", "webhook", "debug", "ssl",
                  "timeout", "latency", "payload", "curl", "oauth", "json", "rest"}
    # Frustration indicators
    frustrated_words = {"worst", "angry", "terrible", "frustrated", "hate", "broken",
                        "useless", "garbage", "awful", "horrible", "ridiculous", "stupid"}
    # Business indicators  
    biz_words = {"sla", "pricing", "enterprise", "contract", "invoice", "roi", "timeline",
                 "budget", "executive", "ceo", "cto", "board", "revenue", "compliance"}

    tech_score = sum(1 for w in tech_words if w in msg)
    frust_score = (sum(1 for w in frustrated_words if w in msg)
                   + message.count("!")
                   + message.count("!!!") * 2)
    biz_score = sum(1 for w in biz_words if w in msg)

    if frust_score >= 2:
        return "frustrated_user"
    if tech_score >= biz_score:
        return "technical_expert"
    if biz_score > 0:
        return "business_executive"
    return "technical_expert"
