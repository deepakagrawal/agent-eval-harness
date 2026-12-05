# agent-eval-harness

A small, dependency-free harness for evaluating tool-using LLM agents the
way a deployment decision actually gets made: **accuracy, cost per task,
and cost per finished task** — not leaderboard vibes.

Vendor charts and loss curves don't tell you whether an agent is worth
running in production. This harness runs a frozen task set against an
agent, grades every attempt with strict deterministic graders, prices
each attempt from token usage, and reports the number that matters:
what one *correctly completed* task costs you.

## Quick start

```bash
python run_eval.py                          # baseline agent, no API key needed
python run_eval.py --price-model example-large   # price attempts at a large model's rates
```

Sample output (baseline rule-based agent, priced as `example-large`):

```
Agent: baseline
Tasks: 8  Accuracy: 100.0%
Total cost: $0.0029  Cost/task: $0.0004  Cost/finished task: $0.0004
```

## Design

- **Tasks** (`tasks.jsonl`) — each task names a grader and an expected
  answer. The set is frozen: changing a task mid-comparison invalidates
  the comparison.
- **Graders** (`evalharness/graders.py`) — exact match, numeric
  tolerance, JSON field match, required-term coverage. Strict and
  reproducible by design; an eval you can't reproduce is a story, not a
  measurement.
- **Agents** (`evalharness/agents.py`) — an agent is a callable
  `task -> (output, usage)`. The included baseline is rule-based so the
  pipeline runs offline; implement the same interface to evaluate a real
  LLM-backed agent.
- **Runner** (`evalharness/runner.py`) — executes, grades, and prices
  attempts from a per-model price table, then reports accuracy, cost per
  task, and cost per finished task.

## Why cost per finished task

A cheap model that fails half its tasks is not cheap. A strong model
that finishes nearly everything can cost less *per outcome* than a weak
one that retries, rambles, or fails silently. Evaluating agents on cost
per finished task — measured on your own task set, with your own
graders — is the comparison that survives contact with production.

## Roadmap

- LLM-backed agent adapters (API models and local open weights)
- Multi-attempt / retry policies with cost accounting per policy
- Trajectory graders for multi-step tool use
- Benchmark subsets (public agent benchmarks) as frozen task sets

## License

MIT
