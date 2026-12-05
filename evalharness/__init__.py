"""A small harness for evaluating tool-using LLM agents.

Runs a task set against an agent, grades each attempt, and reports the
metrics that decide whether an agent is worth deploying: accuracy,
average cost per task, and cost per *finished* (correct) task.
"""
