"""
Escalation Agent — decides whether to escalate to a human support agent.
"""
from app.models import PersonaLabel


# ─── Escalation trigger keywords ─────────────────────────────────────────────

_HARD_TRIGGERS = frozenset([
    "human", "agent", "call me", "speak to", "talk to",
    "refund", "legal", "lawsuit", "lawyer", "attorney",
    "complaint", "sue", "court", "fraud", "scam",
    "chargeback", "dispute",
])

_SENTIMENT_TRIGGERS = frozenset([
    "worst", "terrible", "horrible", "useless", "garbage",
    "awful", "hate", "disgusting", "ridiculous", "unacceptable",
    "angry", "furious", "outraged",
])


# ─── Public API ───────────────────────────────────────────────────────────────

def should_escalate(message: str) -> tuple[bool, str]:
    """
    Returns (escalate: bool, reason: str).
    Checks hard triggers (explicit requests, legal/refund keywords),
    strong sentiment signals, and excessive punctuation.
    """
    msg_lower = message.lower()

    # 1. Hard trigger keywords
    for kw in _HARD_TRIGGERS:
        if kw in msg_lower:
            return True, f"Hard trigger keyword detected: '{kw}'"

    # 2. Sentiment triggers
    hit_sentiments = [kw for kw in _SENTIMENT_TRIGGERS if kw in msg_lower]
    if len(hit_sentiments) >= 2:
        return True, f"High-frustration sentiment detected: {hit_sentiments[:3]}"

    # 3. Excessive punctuation (e.g., "!!!" or "???")
    if message.count("!") >= 3:
        return True, "Extreme frustration indicated by repeated exclamation marks"

    return False, ""


def build_handoff_payload(
    message: str,
    persona: PersonaLabel,
    kb_context: str,
    reason: str,
) -> dict:
    """Build the structured human handoff payload."""
    return {
        "detected_persona": persona,
        "customer_message": message,
        "kb_used": kb_context[:500],
        "reason": reason,
    }
