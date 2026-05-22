# 01 — System Prompt & Template Prompts

## What this example demonstrates

Three system prompts run against the same ticket, increasing in specificity:

1. **Loose role** — produces useful prose but no structure
2. **Role + format** — produces JSON but may drift
3. **Role + schema + few-shot** — produces guaranteed-shape JSON with calibrated values

The third one uses Gemini's `response_schema` feature — production-grade structured output.

## Run it

```bash
.venv/bin/python -m 01_system_prompt.main
```

## What to take away

- A system prompt without an output schema can produce anything. Don't ship that.
- Few-shot examples are not just for "teaching the task" — they're for **calibrating values** (here, the severity definitions).
- For repeated extraction, always use a JSON schema if your provider supports one.

## Vocabulary you should be ready to use

- **System instruction / system prompt** — the persistent role/behavior context.
- **User prompt** — the task-specific input.
- **Template prompt** — a reusable prompt with slot variables and consistent format.
- **Few-shot** — examples included in the prompt to demonstrate desired behavior.
- **Output schema / structured output / JSON mode** — provider-enforced output shape.
- **Role-prompting** — assigning a persona/expertise to focus the model.

## Interview line

> "System prompts define scope and constraints. For repeatable extraction I pair them with template prompts that include the output schema and few-shot examples — that gets you consistency and structured data instead of free text. In Gemini I use `response_schema` to enforce the shape at the API level so downstream code doesn't have to defensively parse."

## Follow-on questions an interviewer might ask

- "What happens when the schema doesn't fit a real-world input?" → fallback to a "needs_human_review" field; log; never silently drop.
- "How do you version system prompts in production?" → treat them as code: version-control, evaluate on a golden set before rolling out, A/B against the current prompt.
- "When would you use few-shot vs fine-tuning?" → few-shot when the task changes often or volume is low; fine-tune when the task is stable and you want lower cost / latency / better consistency at scale.
