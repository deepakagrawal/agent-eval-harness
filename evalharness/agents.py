"""Agents under evaluation.

An agent is a callable: task -> (output, usage), where usage counts
input/output tokens so the runner can price the attempt. Swap in a real
LLM-backed agent by implementing the same interface.

`baseline_agent` is a deterministic rule-based agent over the sample
task set — it exists so the harness runs end-to-end with no API key,
and so grader behaviour can be verified against a known system.
"""
import json
import re


def _approx_tokens(text):
    # Rough token proxy (~4 chars/token) for offline cost accounting.
    return max(1, round(len(str(text)) / 4))


class Usage:
    def __init__(self, prompt, completion):
        self.input_tokens = _approx_tokens(prompt)
        self.output_tokens = _approx_tokens(completion)


def baseline_agent(task):
    prompt = task["prompt"]
    kind = task["kind"]
    if kind == "arithmetic":
        nums = [float(x) for x in re.findall(r"-?\d+\.?\d*", prompt)]
        if "each" in prompt and "groups" in prompt:
            out = nums[0] * nums[1]
        elif "total" in prompt or "sum" in prompt:
            out = sum(nums)
        elif "left" in prompt or "remain" in prompt:
            out = nums[0] - sum(nums[1:])
        else:
            out = nums[0]
        output = str(int(out) if out == int(out) else out)
    elif kind == "extraction":
        email = re.search(r"[\w.]+@[\w.]+\.\w+", prompt)
        date = re.search(r"\d{4}-\d{2}-\d{2}", prompt)
        output = json.dumps({
            "email": email.group(0) if email else "",
            "date": date.group(0) if date else "",
        })
    elif kind == "classification":
        text = prompt.lower()
        output = "positive" if any(w in text for w in
                 ("great", "love", "excellent", "fast", "happy")) else "negative"
    elif kind == "summarization_check":
        output = prompt.split(".")[0] + "."
    else:
        output = ""
    return output, Usage(prompt, output)
