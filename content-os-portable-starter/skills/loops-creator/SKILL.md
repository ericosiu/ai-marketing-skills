---
name: loops-creator
description: Design closed-loop agent workflows with state, evaluators, bounded actions, human gates and stop reasons, as opposed to one-shot prompts. Use when designing or reviewing a loop. This is the short portable mirror of the full loops-creator skill.
---

# Loops Creator — Portable Mirror

A true loop persists state and repeatedly observes, evaluates, acts, and stops. A one-shot prompt is not a loop.

Minimum contract:
- objective and measurable exit condition
- authoritative observations and evidence receipts
- evaluator with hard fails and a scored rubric
- bounded actions and retry/concurrency budgets
- persistent state, trace, idempotency, and recovery behavior
- human gates for costly, irreversible, or external actions
- stop reasons: success, plateau, exhausted budget, blocked evidence, or human decision

Keep deterministic checks separate from model judgment. Never let the acting agent self-certify a risky transition when independent review is required.
