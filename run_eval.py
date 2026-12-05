"""Run the sample eval: python run_eval.py [--price-model example-large]"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from evalharness.agents import baseline_agent
from evalharness.runner import load_tasks, run, report

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--price-model", default="baseline",
                    help="price table entry used for cost accounting")
    ap.add_argument("--tasks", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "tasks.jsonl"))
    args = ap.parse_args()
    tasks = load_tasks(args.tasks)
    result = run(tasks, agent="baseline", agent_fn=baseline_agent,
                 price_model=args.price_model)
    report(result)
