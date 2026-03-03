"""
Orchestrator — controls the multi-agent pipeline for persona-adaptive support.

Pipeline:
  QueryIn
    → Persona Agent       (classify persona)
    → Escalation Check    (early exit if needed)
    → Retrieval Agent     (fetch KB context)
    → Response Agent      (generate reply)
    → Critic Agent        (evaluate quality)
    → [Retry once if low score]
    → Final Response
"""
import logging
from app.config import CRITIC_THRESHOLD
from app.models import (
    CritiqueResult,
    EscalationPayload,
    EscalatedResponse,
    SupportResponse,
)
from app.agents.persona_agent import detect_persona
from app.agents.retrieval_agent import retrieve_context
from app.agents.response_agent import generate_reply
from app.agents.critic_agent import evaluate_response
from app.agents.escalation_agent import should_escalate, build_handoff_payload

logger = logging.getLogger(__name__)


def run_pipeline(message: str) -> SupportResponse | EscalatedResponse:
    """
    Execute the full multi-agent pipeline for a customer support query.
    Returns either a resolved SupportResponse or an EscalatedResponse.
    """
    logger.info("Pipeline started | message_len=%d", len(message))

    # ── Step 1: Persona Detection ──────────────────────────────────────────
    persona = detect_persona(message)
    logger.info("Persona detected: %s", persona)

    # ── Step 2: Early Escalation Check (no KB needed) ─────────────────────
    escalate, reason = should_escalate(message)
    if escalate:
        logger.info("Escalation triggered: %s", reason)
        kb_context = retrieve_context(message)  # still fetch for context
        payload = EscalationPayload(**build_handoff_payload(message, persona, kb_context, reason))
        return EscalatedResponse(
            handoff=payload,
            message_to_customer=(
                "I completely understand your frustration, and I want to make sure you get the "
                "best help possible. I'm escalating this to one of our human support specialists "
                "right now — they'll reach out to you shortly with your full context already provided."
            ),
        )

    # ── Step 3: KB Retrieval ───────────────────────────────────────────────
    kb_context = retrieve_context(message)
    logger.info("KB context retrieved | length=%d", len(kb_context))

    # ── Step 4: Response Generation ────────────────────────────────────────
    reply = generate_reply(message, persona, kb_context)
    logger.info("Initial reply generated | length=%d", len(reply))

    # ── Step 5: Critic Evaluation ─────────────────────────────────────────
    critique: CritiqueResult = evaluate_response(message, persona, kb_context, reply)
    logger.info(
        "Critique | alignment=%d tone=%d helpfulness=%d risk=%s",
        critique.semantic_alignment,
        critique.tone_correctness,
        critique.helpfulness,
        critique.hallucination_risk,
    )

    # ── Step 6: Retry if below threshold ──────────────────────────────────
    min_score = min(critique.semantic_alignment, critique.tone_correctness, critique.helpfulness)
    if min_score < CRITIC_THRESHOLD and critique.suggestions:
        logger.info("Score below threshold (%d < %d). Regenerating...", min_score, CRITIC_THRESHOLD)
        refinement_hint = (
            f"Improvement required: {critique.suggestions}\n\n"
            f"Original message: {message}\n\n"
            f"Please produce an improved reply addressing the suggestion above."
        )
        reply = generate_reply(refinement_hint, persona, kb_context)
        # Re-evaluate after retry
        critique = evaluate_response(message, persona, kb_context, reply)
        logger.info("Post-retry critique | alignment=%d tone=%d", critique.semantic_alignment, critique.tone_correctness)

    return SupportResponse(
        persona=persona,
        reply=reply,
        critique=critique,
    )
