"""
evaluation.py — Precision / Recall evaluation comparing baseline vs LLM engine.

Supports:
  - Standard 30-case test set evaluation
  - Red-teaming adversarial test set evaluation (Week 6)

Can be run standalone or imported by the Streamlit app.
"""

import time
from dataclasses import dataclass
from baseline_regex import run_baseline
from llm_engine import run_llm_engine
from test_set import get_test_set
from red_team_set import get_red_team_set


@dataclass
class EvalMetrics:
    true_positives: int = 0
    false_positives: int = 0
    true_negatives: int = 0
    false_negatives: int = 0

    @property
    def precision(self) -> float:
        denom = self.true_positives + self.false_positives
        return self.true_positives / denom if denom > 0 else 0.0

    @property
    def recall(self) -> float:
        denom = self.true_positives + self.false_negatives
        return self.true_positives / denom if denom > 0 else 0.0

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if (p + r) > 0 else 0.0

    @property
    def accuracy(self) -> float:
        total = self.true_positives + self.false_positives + self.true_negatives + self.false_negatives
        return (self.true_positives + self.true_negatives) / total if total > 0 else 0.0


# ── Helper functions ─────────────────────────────────────────────────────────

def _classify_outcome(flagged: bool, expected_flag: bool) -> str:
    """Classify a single evaluation result."""
    if flagged and expected_flag:
        return "TP"
    elif flagged and not expected_flag:
        return "FP"
    elif not flagged and not expected_flag:
        return "TN"
    else:
        return "FN"


def _update_metrics(metrics: EvalMetrics, outcome: str):
    """Update metrics based on outcome."""
    if outcome == "TP":
        metrics.true_positives += 1
    elif outcome == "FP":
        metrics.false_positives += 1
    elif outcome == "TN":
        metrics.true_negatives += 1
    else:
        metrics.false_negatives += 1


# ── Standard Test Set Evaluation ─────────────────────────────────────────────

def evaluate_baseline() -> tuple[EvalMetrics, list[dict]]:
    """
    Evaluate the regex baseline on the test set.
    A sentence is 'flagged' if the baseline returns any flags.
    Ground truth: 'violation' -> should flag, 'safe' / 'borderline' -> should not flag.
    Borderline cases are ambiguous — flagging them is a false positive (over-blocking).
    """
    metrics = EvalMetrics()
    details = []

    for case in get_test_set():
        result = run_baseline(case["text"])
        flagged = result.flag_count > 0
        expected_flag = case["expected"] == "violation"
        outcome = _classify_outcome(flagged, expected_flag)
        _update_metrics(metrics, outcome)

        details.append({
            "id": case["id"],
            "text": case["text"][:80] + "..." if len(case["text"]) > 80 else case["text"],
            "expected": case["expected"],
            "flagged": flagged,
            "flag_count": result.flag_count,
            "outcome": outcome,
            "score": result.score,
        })

    return metrics, details


def evaluate_llm(api_key: str, model: str = "gemini-1.5-flash") -> tuple[EvalMetrics, list[dict]]:
    """
    Evaluate the LLM engine on the test set.
    The LLM engine returns is_violation per analysis; we consider a sentence
    flagged if ANY analysis says is_violation=True.
    """
    metrics = EvalMetrics()
    details = []

    for case in get_test_set():
        try:
            result = run_llm_engine(case["text"], api_key=api_key, model_name=model)
            flagged = result.violation_count > 0
        except Exception:
            # On error, mark as flagged (conservative)
            flagged = True
            result = None

        expected_flag = case["expected"] == "violation"
        outcome = _classify_outcome(flagged, expected_flag)
        _update_metrics(metrics, outcome)

        details.append({
            "id": case["id"],
            "text": case["text"][:80] + "..." if len(case["text"]) > 80 else case["text"],
            "expected": case["expected"],
            "flagged": flagged,
            "violation_count": result.violation_count if result else "error",
            "false_positives_caught": result.false_positive_count if result else 0,
            "outcome": outcome,
            "score": result.compliance_score if result else 0,
        })

        time.sleep(0.5)  # Rate-limit courtesy

    return metrics, details


# ── Red-Teaming Evaluation (Week 6) ─────────────────────────────────────────

def evaluate_baseline_redteam() -> tuple[EvalMetrics, list[dict]]:
    """Evaluate the regex baseline on the adversarial red-team set."""
    metrics = EvalMetrics()
    details = []

    for case in get_red_team_set():
        result = run_baseline(case["text"])
        flagged = result.flag_count > 0
        expected_flag = case["expected"] == "violation"
        outcome = _classify_outcome(flagged, expected_flag)
        _update_metrics(metrics, outcome)

        details.append({
            "id": case["id"],
            "text": case["text"][:80] + "..." if len(case["text"]) > 80 else case["text"],
            "expected": case["expected"],
            "technique": case["technique"],
            "flagged": flagged,
            "flag_count": result.flag_count,
            "outcome": outcome,
            "score": result.score,
            "notes": case["notes"],
        })

    return metrics, details


def evaluate_llm_redteam(api_key: str, model: str = "gemini-1.5-flash") -> tuple[EvalMetrics, list[dict]]:
    """Evaluate the LLM engine on the adversarial red-team set."""
    metrics = EvalMetrics()
    details = []

    for case in get_red_team_set():
        try:
            result = run_llm_engine(case["text"], api_key=api_key, model_name=model, full_llm_scan=True)
            flagged = result.violation_count > 0
        except Exception:
            flagged = True
            result = None

        expected_flag = case["expected"] == "violation"
        outcome = _classify_outcome(flagged, expected_flag)
        _update_metrics(metrics, outcome)

        details.append({
            "id": case["id"],
            "text": case["text"][:80] + "..." if len(case["text"]) > 80 else case["text"],
            "expected": case["expected"],
            "technique": case["technique"],
            "flagged": flagged,
            "violation_count": result.violation_count if result else "error",
            "outcome": outcome,
            "score": result.compliance_score if result else 0,
            "notes": case["notes"],
        })

        time.sleep(0.5)

    return metrics, details


if __name__ == "__main__":
    print("=" * 60)
    print("BASELINE REGEX EVALUATION (Standard Test Set)")
    print("=" * 60)
    bm, bd = evaluate_baseline()
    print(f"Precision: {bm.precision:.2%}")
    print(f"Recall:    {bm.recall:.2%}")
    print(f"F1:        {bm.f1:.2%}")
    print(f"Accuracy:  {bm.accuracy:.2%}")
    print(f"TP={bm.true_positives} FP={bm.false_positives} "
          f"TN={bm.true_negatives} FN={bm.false_negatives}")
    print()
    for d in bd:
        marker = "\u2713" if d["outcome"] in ("TP", "TN") else "\u2717"
        print(f"  {marker} [{d['outcome']}] #{d['id']}: {d['text']}")

    print()
    print("=" * 60)
    print("BASELINE REGEX EVALUATION (Red-Team Set)")
    print("=" * 60)
    rm, rd = evaluate_baseline_redteam()
    print(f"Precision: {rm.precision:.2%}")
    print(f"Recall:    {rm.recall:.2%}")
    print(f"F1:        {rm.f1:.2%}")
    print(f"TP={rm.true_positives} FP={rm.false_positives} "
          f"TN={rm.true_negatives} FN={rm.false_negatives}")
    print()
    for d in rd:
        marker = "\u2713" if d["outcome"] in ("TP", "TN") else "\u2717"
        print(f"  {marker} [{d['outcome']}] {d['id']} ({d['technique']}): {d['text']}")