<<<<<<< HEAD
# Persona-Adaptive Customer Support Agent

> **Multi-Agent AI Orchestration System** — Built to demonstrate production-grade AI pipeline design for customer support automation.

---

## 🚀 Project Overview

A persona-adaptive AI support system that dynamically classifies customers, retrieves knowledge base articles, generates tone-matched responses, evaluates quality through a critic loop, and escalates to human agents when required.

**Inspired by Antigravity Multi-Agent Architecture** — same orchestration patterns used in production AI video generation pipelines.

---

## 🏗️ System Architecture

```
Customer Message
       │
       ▼
┌──────────────────┐
│  Persona Agent   │  → Classifies: technical_expert | frustrated_user | business_executive
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Escalation Agent │  → Early exit on: legal/refund threats, "human" requests, rage signals
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Retrieval Agent  │  → KB search + LLM-assisted article selection (15+ articles)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Response Agent  │  → Tone-adaptive reply (technical | empathetic | executive)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Critic Agent    │  → Scores: KB alignment, tone, helpfulness, hallucination risk
└────────┬─────────┘
         │ score < 7?
         ▼
    Retry once → Final Response / Human Handoff
```

---

## ✅ Key Features

| Feature | Implementation |
|---|---|
| **Persona Detection** | LLM classification (GPT-4o-mini) + rule-based fallback |
| **KB Retrieval** | LLM-assisted article selection + keyword scoring |
| **Tone Adaptation** | Persona-specific system prompts per agent call |
| **Quality Control** | Critic agent scores 3 dimensions + hallucination risk |
| **Escalation Pipeline** | Keyword + sentiment triggers → structured handoff JSON |
| **Mock Mode** | Full offline mode — no API key needed |
| **Chat UI** | Premium dark-mode frontend with live agent status |

---

## 📁 Project Structure

```
persona-support-agent/
├── main.py                    # FastAPI app — /health, /support, serves UI
├── pyproject.toml             # Project metadata + FastAPI CLI config
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variable template
├── app/
│   ├── config.py              # Settings: API key, model, mock mode, threshold
│   ├── models.py              # Pydantic schemas: QueryIn, SupportResponse, etc.
│   ├── orchestrator.py        # 6-step pipeline controller
│   └── agents/
│       ├── persona_agent.py   # LLM + rule-based persona classification
│       ├── retrieval_agent.py # KB search with LLM-assisted selection
│       ├── response_agent.py  # Tone-adaptive reply generation
│       ├── critic_agent.py    # Structured quality evaluation (JSON scores)
│       └── escalation_agent.py # Escalation triggers + handoff builder
├── kb/
│   └── knowledge_base.json    # 15 structured help articles
└── static/
    └── index.html             # Premium dark-mode chat UI
```

---

## ⚡ Quick Start

### 1. Clone / navigate to the project

```powershell
cd "persona-support-agent"
```

### 2. Activate virtual environment

```powershell
.\venv\Scripts\activate
```

### 3. Configure environment

```powershell
copy .env.example .env
# Edit .env and add your OPENAI_API_KEY
# OR set USE_MOCK=true to run without an API key
```

### 4. Run the server

```powershell
fastapi dev main.py
```

### 5. Open in browser

| URL | Purpose |
|---|---|
| `http://127.0.0.1:8000` | 💬 Chat UI |
| `http://127.0.0.1:8000/docs` | 📚 Swagger API docs |
| `http://127.0.0.1:8000/health` | ✅ Health check |

---

## 🧪 Test Cases

```powershell
# Technical expert — 429 error
Invoke-RestMethod -Uri http://127.0.0.1:8000/support -Method POST `
  -ContentType "application/json" -Body '{"message": "I am getting 429 error in API"}'

# Frustrated user — escalation triggered
Invoke-RestMethod -Uri http://127.0.0.1:8000/support -Method POST `
  -ContentType "application/json" -Body '{"message": "Your app is not working!!! I want a human"}'

# Business executive — SLA inquiry  
Invoke-RestMethod -Uri http://127.0.0.1:8000/support -Method POST `
  -ContentType "application/json" -Body '{"message": "Do you offer SLA for enterprise plan?"}'
```

---

## 📊 API Response Schema

### Resolved Response (`status: "resolved"`)

```json
{
  "status": "resolved",
  "persona": "technical_expert",
  "reply": "Here are the steps to resolve the 429 error...",
  "critique": {
    "semantic_alignment": 9,
    "tone_correctness": 8,
    "helpfulness": 9,
    "hallucination_risk": "Low",
    "suggestions": null
  }
}
```

### Escalated Response (`status: "escalated"`)

```json
{
  "status": "escalated",
  "handoff": {
    "detected_persona": "frustrated_user",
    "customer_message": "I want a human agent now!!!",
    "kb_used": "...",
    "reason": "Hard trigger keyword detected: 'human'"
  },
  "message_to_customer": "I'm escalating this to our support team..."
}
```

---

## 🔧 Configuration

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | — | OpenAI API key (required for LLM mode) |
| `OPENAI_MODEL` | `gpt-4o-mini` | LLM model to use |
| `USE_MOCK` | `false` | Run fully offline with rule-based agents |
| `CRITIC_THRESHOLD` | `7` | Min critic score before response retry |

---

## 🛠️ ML/AI Techniques Used

- **LLM Classification** — zero-shot persona labeling via structured prompting
- **Retrieval-Augmented Generation (RAG)** — grounding responses in KB content
- **Critic Loop** — self-evaluation with automated retry below threshold
- **Structured Outputs** — JSON schema enforcement for critique and escalation
- **Prompt Engineering** — persona-specific tone maps and strict KB grounding rules
- **Sentiment Analysis** — keyword + heuristic escalation signal detection

---

## 👤 Author

Built as an AI/ML internship assignment demonstrating multi-agent orchestration, RAG pipelines, and production system design principles.
=======
# persona-adaptive-support-agent
Multi-agent Persona-Adaptive Customer Support Agent built using LLMs, RAG-based knowledge retrieval, tone adaptation, and escalation workflow. Designed with scalable AI orchestration architecture.
>>>>>>> 9e787c8e003b06bc087c96df154e6ee999d40726
