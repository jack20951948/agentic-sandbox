# agentic-ai-sandbox

A focused learning playground for an AI agentic architecture interview.

Nine small experiments, each isolating one concept the interviewer is likely to ask about: system prompts, skills, context engineering, RAG, hybrid vector+graph memory, eval harnesses, prompt caching, model routing, and a small agent loop.

This is **not** a production system. It is a place to get hands dirty fast and have concrete things to reference in the interview ("when I built X, I noticed Y").

See [PLAN.md](./PLAN.md) for the full syllabus and per-example interview talking points.

## Setup

### 1. Python env

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Credentials

You can use either Vertex AI (recommended for interview signal — you'll have GCP usage to point to) or the Gemini Developer API (faster to start).

Copy the example env file:

```bash
cp .env.example .env
```

**Option A — Vertex AI** (recommended):
1. Create a GCP project at [console.cloud.google.com](https://console.cloud.google.com) (use the free $300 trial).
2. Enable the Vertex AI API.
3. Install gcloud CLI and run `gcloud auth application-default login`.
4. Fill in `GOOGLE_CLOUD_PROJECT` in `.env` and set `GOOGLE_GENAI_USE_VERTEXAI=true`.

**Option B — Gemini Developer API** (faster, but doesn't close your GCP gap):
1. Get a key at [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey).
2. Set `GEMINI_API_KEY` in `.env`.

### 3. Verify

```bash
.venv/bin/python -m 01_system_prompt.main
```

## Layout

```
agentic-sandbox/
├── README.md
├── PLAN.md              # Syllabus + interview talking points
├── requirements.txt
├── .env.example
├── data/
│   └── tickets.json     # 20 synthetic engineering tickets (shared across examples)
├── common/
│   └── utils.py         # Client setup, data loading, cost tracker
├── 01_system_prompt/
├── 02_skill_loading/
├── 03_context_engineering/
├── 04_rag_basic/
├── 05_memory_graph/
├── 06_eval_harness/
├── 07_prompt_caching/
├── 08_model_routing/
└── 09_mini_agent/
```

## Philosophy

- **Concrete over abstract.** Every concept should produce a console output you can stare at.
- **Cheap to iterate.** Each example runs in under a minute.
- **Mention real numbers.** Print tokens, costs, retrieval scores — they become interview anecdotes.
- **Workflow first, agent last.** Most patterns here are workflows. The agent loop comes last on purpose.
