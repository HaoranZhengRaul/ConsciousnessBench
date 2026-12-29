"""Reproduce descriptive statistics from the released ConsciousnessBench trials."""

import argparse
import csv
import json
import math
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import StatisticsError, correlation, mean, stdev, variance


def read_trials(path):
    """Index by model, theory, question and iteration, independent of CSV row order."""
    trials = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            key = (
                row["model"],
                row["theory_abbr"],
                row["question_id"],
                int(row["iteration"]),
            )
            if key in trials:
                raise ValueError(f"Duplicate trial: {key}")
            score, confidence = int(row["raw_score"]), float(row["self_conf"])
            if not 0 <= score <= 4 or not 0 <= confidence <= 100:
                raise ValueError(f"Invalid score or confidence: {key}")
            if row["is_thinking_model"] not in ("True", "False"):
                raise ValueError(f"Invalid thinking flag: {key}")
            trials[key] = (score, confidence, row["is_thinking_model"])
    return trials


def pearson(x, y):
    try:
        return correlation(x, y)
    except StatisticsError:
        # A constant series has undefined correlation, not zero correlation.
        return None


def summarize(trials):
    models = sorted({model for model, _, _, _ in trials})
    questions = [
        (t, f"Q{i}") for t in ("AE", "AST", "GWT", "HOT", "PP") for i in range(1, 8)
    ]
    iterations = (1, 2, 3)
    expected = {(m, t, q, i) for m in models for t, q in questions for i in iterations}
    if len(models) != 8 or trials.keys() != expected:
        raise ValueError("Expected 8 models × 5 theories × Q1–Q7 × iterations 1–3")

    scores = defaultdict(list)
    confidence = defaultdict(list)
    theory_scores = defaultdict(list)
    by_flag = defaultdict(list)
    flags = {}
    for (model, theory, _, _), (score, conf, flag) in sorted(trials.items()):
        if flags.setdefault(model, flag) != flag:
            raise ValueError(f"Inconsistent thinking flag: {model}")
        scores[model].append(score)
        confidence[model].append(conf)
        theory_scores[theory].append(score)
        by_flag[flag].append(score)

    if set(by_flag) != {"True", "False"}:
        raise ValueError("Expected both thinking and standard models")
    report = {}
    for model in models:
        repeats = [
            [trials[model, t, q, i][0] for t, q in questions] for i in iterations
        ]
        pairs = [pearson(x, y) for x, y in combinations(repeats, 2)]
        report[model] = {
            "mean_percent": mean(scores[model]) * 25,
            "sd_percent": stdev(scores[model]) * 25,
            "retest_r": mean(pairs) if None not in pairs else None,
            "confidence_r": pearson(scores[model], confidence[model]),
        }

    overall = mean(score for group in scores.values() for score in group)
    between = sum(len(g) * (mean(g) - overall) ** 2 for g in scores.values())
    within = sum((len(g) - 1) * variance(g) for g in scores.values())
    df_between, df_within = len(models) - 1, len(trials) - len(models)
    pooled = sum((len(g) - 1) * variance(g) for g in by_flag.values())
    pooled_sd = math.sqrt(pooled / (len(trials) - 2))
    difference = mean(by_flag["True"]) - mean(by_flag["False"])
    return {
        "trials": len(trials),
        "models": report,
        "theory_mean_percent": {k: mean(v) * 25 for k, v in theory_scores.items()},
        "thinking_minus_standard_d": difference / pooled_sd if pooled_sd else None,
        "model_anova": {
            "df": [df_between, df_within],
            "F": (between / df_between) / (within / df_within) if within else None,
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path(__file__).parent / "data")
    args = parser.parse_args()
    scores = read_trials(args.data / "consolidated_ai_consciousness_data.csv")
    full = read_trials(args.data / "composite_ai_consciousness_data.csv")
    if scores != full:
        raise SystemExit(
            "The two CSVs disagree on trials, scores, confidence or grouping."
        )
    print(json.dumps(summarize(scores), indent=2, sort_keys=True, allow_nan=False))
