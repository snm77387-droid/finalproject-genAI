"""
baseline_regex.py — Status-Quo Keyword Blocker (Baseline)

A simple regex-based compliance checker that flags any occurrence of
pre-defined forbidden advertising terms regardless of context.
This is the baseline that the LLM-powered engine must beat.
"""

import re
from dataclasses import dataclass, field

# ── Forbidden term bank ──────────────────────────────────────────────────────
# Each tuple: (pattern, severity, category, readable_label)
# severity: "high" = likely illegal superlative / medical claim
#           "medium" = comparative or misleading
#           "low" = borderline / caution

FORBIDDEN_TERMS: list[tuple[str, str, str, str]] = [
    # Absolute superlatives
    (r"\bno\.?\s*1\b", "high", "superlative", "No. 1 / Number One"),
    (r"\b(the\s+)?best\b", "high", "superlative", "Best"),
    (r"\btop[\s-]?rated\b", "high", "superlative", "Top-rated"),
    (r"\b#\s*1\b", "high", "superlative", "#1"),
    (r"\bfirst[\s-]?ever\b", "high", "superlative", "First-ever"),
    (r"\bonly\s+one\b", "medium", "superlative", "Only one"),
    (r"\bmost\s+advanced\b", "high", "superlative", "Most advanced"),
    (r"\bunrivaled\b", "high", "superlative", "Unrivaled"),
    (r"\bunmatched\b", "high", "superlative", "Unmatched"),
    (r"\bultimate\b", "medium", "superlative", "Ultimate"),
    (r"\bperfect\b", "medium", "superlative", "Perfect"),
    (r"\bguaranteed\b", "medium", "superlative", "Guaranteed"),
    (r"\b100\s*%\s*(effective|safe|natural|pure|organic)\b", "high", "superlative", "100% [claim]"),
    (r"\bin\s+the\s+(world|universe|country|nation|industry)\b", "high", "superlative", "In the world/universe"),

    # Medical / health claims
    (r"\bcures?\b", "high", "medical", "Cure(s)"),
    (r"\bheals?\b", "high", "medical", "Heal(s)"),
    (r"\btreat(s|ment)?\b", "high", "medical", "Treat(s)/Treatment"),
    (r"\bprevents?\s+(disease|cancer|diabetes|illness)", "high", "medical", "Prevents disease"),
    (r"\bclinically\s+proven\b", "high", "medical", "Clinically proven"),
    (r"\bdoctor[\s-]?recommended\b", "medium", "medical", "Doctor-recommended"),
    (r"\bFDA[\s-]?approved\b", "high", "medical", "FDA-approved"),
    (r"\banti[\s-]?aging\b", "medium", "medical", "Anti-aging"),
    (r"\bweight[\s-]?loss\b", "medium", "medical", "Weight loss"),
    (r"\bdetox\b", "medium", "medical", "Detox"),
    (r"\bimmune\s+boost\b", "high", "medical", "Immune boost"),

    # Misleading / deceptive
    (r"\brisk[\s-]?free\b", "medium", "misleading", "Risk-free"),
    (r"\bfree\s+gift\b", "low", "misleading", "Free gift"),
    (r"\blimited[\s-]?time\s+only\b", "low", "misleading", "Limited-time only"),
    (r"\bact\s+now\b", "low", "misleading", "Act now"),
    (r"\bmiracle\b", "high", "misleading", "Miracle"),
    (r"\bmagic(al)?\b", "medium", "misleading", "Magic/Magical"),
    (r"\bsecret\s+(formula|ingredient|method)\b", "medium", "misleading", "Secret formula/ingredient"),
    (r"\bscientifically\s+proven\b", "high", "misleading", "Scientifically proven"),
    (r"\binstant\s+results\b", "high", "misleading", "Instant results"),
]


@dataclass
class RegexFlag:
    """One flagged match from the regex baseline."""
    term_label: str
    matched_text: str
    severity: str          # high | medium | low
    category: str          # superlative | medical | misleading
    start: int
    end: int


@dataclass
class BaselineResult:
    """Full result of the regex baseline scan."""
    flags: list[RegexFlag] = field(default_factory=list)
    score: float = 100.0   # starts at 100 (clean), deductions per flag
    verdict: str = "PASS"

    @property
    def flag_count(self) -> int:
        return len(self.flags)


def run_baseline(text: str) -> BaselineResult:
    """
    Scan *text* with every regex pattern and return all matches.
    Score: start at 100, deduct per severity (high=-15, medium=-8, low=-3).
    """
    result = BaselineResult()
    deductions = {"high": 15, "medium": 8, "low": 3}

    for pattern, severity, category, label in FORBIDDEN_TERMS:
        for m in re.finditer(pattern, text, re.IGNORECASE):
            result.flags.append(
                RegexFlag(
                    term_label=label,
                    matched_text=m.group(),
                    severity=severity,
                    category=category,
                    start=m.start(),
                    end=m.end(),
                )
            )
            result.score -= deductions.get(severity, 5)

    result.score = max(result.score, 0.0)
    if result.score >= 80:
        result.verdict = "PASS"
    elif result.score >= 50:
        result.verdict = "REVIEW"
    else:
        result.verdict = "FAIL"

    return result
