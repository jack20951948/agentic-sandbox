# Project Plan — 9 Examples in ~10-15 hours

Each folder is a focused, runnable experiment. Each one teaches **one concept**, **one vocabulary cluster**, and gives you **one concrete thing to say in the interview**.

Order matters. 01 → 09 builds up.

---

## 01 — System Prompt & Template Prompts
**Concept**: How instructions shape LLM behavior.
**Build**: Take a raw ticket from `data/tickets.json` and use a system prompt + template prompt to extract structured fields (component, severity, root_cause, fix_pattern) as JSON. Run the same input through 2 different system prompts; compare outputs.
**Vocab**: system instruction, user prompt, few-shot, role-prompting, output schema, structured output (JSON mode), `response_schema`, `response_mime_type`.
**Interview line**: *"System prompts define scope and constraints. For repeatable extraction I pair them with template prompts that include the output schema and few-shot examples — that gets you consistency and structured data instead of free text."*

## 02 — Skill Loading
**Concept**: Inject large, structured domain knowledge into context. The SKILL.md pattern.
**Build**: Write a small `SKILL.md` (~200-400 lines) for "engineering ticket triage" — procedures for diagnosing common categories, severity rubric, response templates. Load it as system context. Compare answer quality with vs without the skill.
**Vocab**: SKILL.md, skill loading, just-in-time skill discovery, hierarchical skills, agentic context.
**Interview line**: *"Skills package the procedures the base model wasn't trained on. I built one at AMD for Panel Replay that teammates use daily. In this prototype it teaches the agent our triage heuristics — answer quality jumps meaningfully versus baseline."*

## 03 — Context Engineering
**Concept**: Deciding what fits in a finite context window. The central design problem.
**Build**: Build a context budgeter. Given a max token budget, fit: (1) skill content, (2) tool schemas, (3) retrieved memories, (4) conversation history. Truncate in priority order. Print what got in and what got cut.
**Vocab**: context engineering, context budget, context window, attention sinks, prompt structure.
**Interview line**: *"Context engineering is the trade-off between preloaded vs retrieved. Preloaded is cached and nearly free; retrieved is query-specific. I prioritize skill (cached) > tools > retrieved > history. When I exceed budget, history compresses first — it's the most recoverable."*

## 04 — RAG (Vector Search)
**Concept**: Retrieve relevant context per query instead of stuffing the corpus.
**Build**: Embed all 20 tickets with `gemini-embedding-001`. Store in local ChromaDB. For each new query, embed → top-k retrieve → inject as context. Compare answer quality with vs without retrieval.
**Vocab**: embedding, vector store, cosine similarity, top-k, chunking, hybrid search, dense vs sparse retrieval, reranking.
**Interview line**: *"RAG is the foundational pattern. The trade-offs are chunk size (small loses context, large dilutes relevance), retrieval depth (top-k tuning), and dense-only versus hybrid (dense + BM25). For repeated invariants you cache the prefix; for query-specific data you retrieve."*

## 05 — Memory: Vector + Graph
**Concept**: Vector search alone misses explicit relationships. Add a graph layer.
**Build**: Extend 04. Use `gemini-2.5-flash` to extract entities (component, root_cause, fix_pattern) per ticket. Store as a simple adjacency JSON. On query: vector search → 1-hop graph traversal → return expanded context.
**Vocab**: long-term memory, episodic vs semantic memory, knowledge graph, GraphRAG, entity extraction, hybrid retrieval.
**Interview line**: *"Vectors give semantic similarity but miss explicit relationships like 'this fix touched component X, which appears in tickets Y and Z.' I combine them: vector for retrieval, graph for context expansion. This is what I'm architecting for my team at AMD."*

## 06 — Eval Harness
**Concept**: You can't ship without measurement.
**Build**: A `golden_set.json` with 10 queries and expected ticket IDs. Compute recall@5 for the retrieval step. Add an LLM-as-judge that scores final answers 1-5 with a rubric.
**Vocab**: eval, golden set, recall@k, precision@k, LLM-as-judge, online vs offline eval, regression eval.
**Interview line**: *"I structure evals in three layers: retrieval evals (recall@k against a golden set), answer-quality evals (LLM-as-judge with a rubric), and end-to-end task success. At AMD I went further and built an FSM-based eval harness for our Replay skill — it validates LLM-generated changes against state-machine semantics, not just text similarity."*

## 07 — Prompt Caching
**Concept**: Cache the invariant prefix. Huge cost win when the prefix is big and stable.
**Build**: Use Vertex AI explicit context caching (`client.caches.create(...)` with `CreateCachedContentConfig`). Cache the system prompt + skill content. Run 5 queries against cached vs uncached; compare token counts and the `cached_content_token_count` field.
**Vocab**: prompt caching, context caching, explicit cache, implicit cache, `cached_content`, `CachedContent`, TTL, KV cache, time-to-first-token.
**Interview line**: *"When the invariant prefix is large — system + skill + tool schemas — caching is a no-brainer. On Vertex AI, `CachedContent` objects give you 90% off cached tokens versus standard input. Implicit caching is on by default; explicit caching gives you control over TTL and guarantees of cache hits."*

## 08 — Model Routing
**Concept**: Don't pay for the biggest model on every call.
**Build**: Two-stage pipeline. Flash classifies severity + extracts entities. Pro is only called for "critical" or "high" tickets — generates the full diagnosis. Compare total cost vs running everything on Pro.
**Vocab**: model routing, model cascading, cost-quality trade-off, distillation, ensemble inference.
**Interview line**: *"Most systems waste money calling the biggest model for every step. I route: Flash for high-volume cheap work (classification, entity extraction, summaries), Pro only for final synthesis where quality matters. In real deployments this typically produces 5-10x cost reduction with negligible quality loss."*

## 09 — Mini Agent (Putting It Together)
**Concept**: Bring the pieces into a minimal bounded agent loop.
**Build**: A simple ReAct-style loop with two tools: `search_tickets(query)` and `summarize_findings(ticket_ids)`. User query → loop (max 3 iterations) → final answer. Use the skill, retrieval, eval harness, caching, and routing from prior examples.
**Vocab**: ReAct, agent loop, tool use, function calling, max iterations, agent termination, agent-vs-workflow.
**Interview line**: *"I deliberately kept the agentic part minimal — a bounded 3-iteration loop with two tools. Most of the system is workflow because workflow is cheaper, more predictable, and easier to eval. The agent layer only kicks in when the user's query is open-ended enough to actually need dynamic tool selection. Defaulting to 'let's make it an agent' is a junior move."*

---

## Suggested daily pacing (parallel with concept review)

| Day | Concept review | Build |
|-----|---------------|-------|
| 1 | Agent fundamentals (done) | Env setup + 01 |
| 2 | RAG + memory | 02 + 03 |
| 3 | Evals + observability | 04 + 05 |
| 4 | GCP / Vertex AI | 06 + 07 |
| 5 | Production concerns | 08 + 09 |
| 6 | (catch-up day) | Polish, fill gaps |
| 7 | Mock case #1 | — |
| 8 | Mock case #2 | — |
| 9 | Mock case #3 | — |
| 10 | Consultant discovery drill | — |
| 11 | Full end-to-end mock | — |
| 12 | Polish project narrative | — |
| 13 | Light review | — |
| 14 | Rest | — |
