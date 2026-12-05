"""Eval runner: executes a task set, grades attempts, prices them.

The headline metric is cost per finished task — total spend divided by
tasks completed correctly. Accuracy alone hides waste; cost alone hides
failure. Deployment decisions need both.
"""
import json

# USD per 1M tokens (input, output) — edit to the model you are testing.
PRICES = {
    "baseline": (0.0, 0.0),
    "example-small": (0.10, 0.50),
    "example-large": (8.00, 40.00),
}


def price(usage, model):
    pin, pout = PRICES[model]
    return (usage.input_tokens * pin + usage.output_tokens * pout) / 1_000_000


def run(tasks, agent, agent_fn, price_model="baseline"):
    rows, total_cost, passed = [], 0.0, 0
    for task in tasks:
        output, usage = agent_fn(task)
        from .graders import grade
        ok = grade(task, output)
        cost = price(usage, price_model)
        total_cost += cost
        passed += ok
        rows.append({**task, "output": output, "passed": ok, "cost": cost})
    n = len(tasks)
    return {
        "agent": agent,
        "tasks": n,
        "accuracy": passed / n if n else 0.0,
        "total_cost": total_cost,
        "cost_per_task": total_cost / n if n else 0.0,
        "cost_per_finished_task": total_cost / passed if passed else float("inf"),
        "rows": rows,
    }


def load_tasks(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def report(result):
    print(f"Agent: {result['agent']}")
    print(f"Tasks: {result['tasks']}  Accuracy: {result['accuracy']:.1%}")
    print(f"Total cost: ${result['total_cost']:.4f}  "
          f"Cost/task: ${result['cost_per_task']:.4f}  "
          f"Cost/finished task: ${result['cost_per_finished_task']:.4f}")
    for r in result["rows"]:
        mark = "PASS" if r["passed"] else "FAIL"
        print(f"  [{mark}] {r['id']}: expected {r['expected']!r}, got {r['output']!r}")
