"""
Retrieval Agent — finds the most relevant knowledge base articles for a query.
"""
import json
import re
from functools import lru_cache
from typing import Any
from app.config import KB_PATH, OPENAI_API_KEY, OPENAI_MODEL, USE_MOCK


# ─── KB loading ───────────────────────────────────────────────────────────────

@lru_cache(maxsize=1)
def _load_kb() -> list[dict[str, Any]]:
    with open(KB_PATH, encoding="utf-8") as f:
        return json.load(f)


# ─── Public API ───────────────────────────────────────────────────────────────

def retrieve_context(message: str, top_k: int = 2) -> str:
    """
    Return a formatted string of the most relevant KB articles.
    Uses LLM-assisted retrieval when available, keyword matching otherwise.
    """
    kb = _load_kb()
    if USE_MOCK or not OPENAI_API_KEY:
        articles = _keyword_retrieve(message, kb, top_k)
    else:
        articles = _llm_retrieve(message, kb, top_k)
    return _format_articles(articles)


# ─── Keyword retrieval ────────────────────────────────────────────────────────

def _keyword_retrieve(message: str, kb: list[dict], top_k: int) -> list[dict]:
    msg = message.lower()
    scored: list[tuple[int, dict]] = []
    for article in kb:
        score = sum(1 for tag in article["tags"] if tag in msg)
        # Also match words from title
        title_words = re.findall(r"\w+", article["title"].lower())
        score += sum(1 for w in title_words if len(w) > 3 and w in msg)
        scored.append((score, article))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = [a for _, a in scored if _ > 0][:top_k]
    return top if top else [scored[0][1]]  # always return at least one


# ─── LLM-assisted retrieval ───────────────────────────────────────────────────

_RETRIEVE_PROMPT = """\
You are a Knowledge Retrieval Agent for a customer support system.

Given the customer message and a list of KB article IDs with titles, return the IDs \
of the {top_k} most relevant articles that would help answer the message.

Return ONLY a JSON array of article IDs, e.g.: ["api-rate-limits", "pricing-plans"]
Do NOT include explanations.

Customer message:
{message}

Available articles:
{article_list}
"""


def _llm_retrieve(message: str, kb: list[dict], top_k: int) -> list[dict]:
    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_API_KEY)
    article_list = "\n".join(f"- {a['id']}: {a['title']}" for a in kb)
    prompt = _RETRIEVE_PROMPT.format(
        top_k=top_k, message=message, article_list=article_list
    )

    try:
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=100,
        )
        raw = resp.choices[0].message.content.strip()
        ids: list[str] = json.loads(raw)
        kb_by_id = {a["id"]: a for a in kb}
        articles = [kb_by_id[i] for i in ids if i in kb_by_id]
        return articles[:top_k] if articles else _keyword_retrieve(message, kb, top_k)
    except Exception:
        return _keyword_retrieve(message, kb, top_k)


# ─── Formatting ───────────────────────────────────────────────────────────────

def _format_articles(articles: list[dict]) -> str:
    parts: list[str] = []
    for a in articles:
        parts.append(f"### {a['title']}\n{a['content']}")
    return "\n\n".join(parts)
