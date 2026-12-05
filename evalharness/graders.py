"""Graders: one function per grading strategy.

A grader takes (expected, actual) and returns True/False. Graders are
deliberately strict and deterministic — an eval you cannot reproduce is
a story, not a measurement.
"""
import json
import re


def exact_match(expected, actual):
    return str(expected).strip().lower() == str(actual).strip().lower()


def numeric_tolerance(expected, actual, tol=0.01):
    try:
        return abs(float(actual) - float(expected)) <= tol * max(1.0, abs(float(expected)))
    except (TypeError, ValueError):
        return False


def json_fields(expected, actual):
    """Actual may be a JSON string or dict; every expected field must match."""
    if isinstance(actual, str):
        try:
            actual = json.loads(actual)
        except json.JSONDecodeError:
            return False
    if not isinstance(actual, dict):
        return False
    return all(str(actual.get(k)).strip().lower() == str(v).strip().lower()
               for k, v in expected.items())


def contains_all(expected, actual):
    text = str(actual).lower()
    return all(str(term).lower() in text for term in expected)


GRADERS = {
    "exact_match": exact_match,
    "numeric_tolerance": numeric_tolerance,
    "json_fields": json_fields,
    "contains_all": contains_all,
}


def grade(task, output):
    fn = GRADERS[task["grader"]]
    return fn(task["expected"], output)
