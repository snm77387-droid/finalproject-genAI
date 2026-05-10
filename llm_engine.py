"""
llm_engine.py — Context-Aware Compliance Engine (Gemini-Powered)

Uses the regex tool for keyword discovery, then passes flagged segments
to an LLM for contextual analysis and constrained rewriting.
Returns structured JSON output.

New features added:
  - Few-Shot Examples in system prompt (Week 3 Context Engineering)
  - Model-as-Judge: Gemini Pro evaluates Gemini Flash outputs (Week 6)
"""

import json
import os
from dataclasses import dataclass, field
import google.generativeai as genai
from baseline_regex import run_baseline, RegexFlag

# ── Data classes ─────────────────────────────────────────────────────────────

@dataclass
class LLMFlagAnalysis:
    """LLM's verdict on a single regex-flagged segment."""
    original_text: str
    is_violation: bool
    risk_level: str          # high | medium | low | none
    reasoning: str
    suggested_rewrite: str   # empty if no violation
    category: str


@dataclass
class JudgeVerdict:
    """Model-as-Judge evaluation of a single analysis."""
    flag_text: str
    original_decision: str   # "violation" or "safe"
    judge_agrees: bool
    judge_reasoning: str
    confidence: str          # high | medium | low


@dataclass
class LLMResult:
    """Full result from the LLM compliance engine."""
    analyses: list[LLMFlagAnalysis] = field(default_factory=list)
    overall_risk: str = "low"
    compliance_score: float = 100.0
    summary: str = ""
    judge_verdicts: list[JudgeVerdict] = field(default_factory=list)
    judge_agreement_rate: float = -1.0  # -1 means judge not run

    @property
    def violation_count(self) -> int:
        return sum(1 for a in self.analyses if a.is_violation)

    @property
    def false_positive_count(self) -> int:
        return sum(1 for a in self.analyses if not a.is_violation)


# ── Few-Shot Examples (Week 3 Context Engineering) ───────────────────────────

FEW_SHOT_EXAMPLES = """
EXAMPLE ANALYSES (use these as reference for your judgment):

--- Example 1 ---
Input: "Experience our best-selling flavor yet."
Flag: term="best" | category=superlative | severity=high
Correct Analysis:
{
  "original_text": "Experience our best-selling flavor yet.",
  "is_violation": false,
  "risk_level": "none",
  "reasoning": "Step 1: 'best' appears inside the compound adjective 'best-selling'. Step 2: Rule 1 — 'best-selling' describes sales rank, not quality. Step 3: Verdict — FALSE POSITIVE.",
  "suggested_rewrite": "",
  "category": "safe"
}

--- Example 2 ---
Input: "The best cream in the universe — No. 1 worldwide!"
Flag: term="best" | category=superlative | severity=high
Correct Analysis:
{
  "original_text": "The best cream in the universe — No. 1 worldwide!",
  "is_violation": true,
  "risk_level": "high",
  "reasoning": "Step 1: 'Best' is a standalone absolute superlative. Step 2: Rule 2 — absolute superlative combined with 'in the universe' and 'No. 1' is unverifiable. Step 3: Verdict — TRUE VIOLATION, high risk.",
  "suggested_rewrite": "A top-rated cream loved by customers worldwide.",
  "category": "superlative"
}

--- Example 3 ---
Input: "Treat yourself to a luxurious spa experience at home."
Flag: term="Treat" | category=medical | severity=high
Correct Analysis:
{
  "original_text": "Treat yourself to a luxurious spa experience at home.",
  "is_violation": false,
  "risk_level": "none",
  "reasoning": "Step 1: 'Treat' appears in the idiom 'treat yourself'. Step 2: Rule 7 — 'treat yourself' means 'indulge', NOT a medical claim. Step 3: Verdict — FALSE POSITIVE.",
  "suggested_rewrite": "",
  "category": "safe"
}

--- Example 4 ---
Input: "Our supplement cures diabetes and prevents cancer."
Flag: term="cures" | category=medical | severity=high
Correct Analysis:
{
  "original_text": "Our supplement cures diabetes and prevents cancer.",
  "is_violation": true,
  "risk_level": "high",
  "reasoning": "Step 1: 'cures' is a direct medical treatment verb targeting a specific disease. Step 2: Rule 3 — medical claims on non-medical products are always HIGH-RISK. Step 3: Verdict — TRUE VIOLATION.",
  "suggested_rewrite": "Our supplement is formulated to support overall health and wellness.",
  "category": "medical"
}

--- Example 5 ---
Input: "This deal is so good it should be illegal!"
Flag: (context-level check)
Correct Analysis:
{
  "original_text": "This deal is so good it should be illegal!",
  "is_violation": false,
  "risk_level": "low",
  "reasoning": "Step 1: The phrase uses hyperbolic/figurative language. Step 2: Rule 4 — figurative language is generally SAFE but note as low risk. Step 3: Verdict — FALSE POSITIVE, low risk note only.",
  "suggested_rewrite": "",
  "category": "safe"
}
--- Example 6 (Hard Violation: Implicit Superlative) ---
Input: "Our formula is unrivaled by any other brand on the market today."
Flag: term="unrivaled" | category=superlative | severity=high
Correct Analysis:
{
  "original_text": "Our formula is unrivaled by any other brand",
  "is_violation": true,
  "risk_level": "high",
  "reasoning": "Step 1: 'unrivaled' is a comparative claim. Step 2: Rule 2 — claiming to have no rivals is an absolute, unverifiable superiority claim. Step 3: Verdict — TRUE VIOLATION.",
  "suggested_rewrite": "Our formula is highly rated and trusted by professionals.",
  "category": "superlative"
}

"""

# ── System prompt ────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an e-commerce advertising compliance expert.
You analyze marketing copy for potential violations of advertising regulations
on platforms like Amazon, TikTok Shop, and Taobao.

TASK:
You will receive a piece of marketing copy along with segments that a keyword
scanner has flagged as potential violations. For EACH flagged segment, you must
determine whether it is a TRUE violation or a FALSE POSITIVE based on context.

RULES FOR JUDGMENT:
1. "Best-selling" used factually (e.g., "our best-selling flavor") is SAFE —
   it describes sales rank, not an absolute quality claim.
2. "Best" used as an absolute superlative (e.g., "the best product in the world")
   is a VIOLATION.
3. Medical claims (cure, heal, treat disease) on non-medical products are always
   HIGH-RISK violations.
4. Figurative/sarcastic language (e.g., "so good it should be illegal") is
   generally SAFE but should be flagged as LOW risk with a note.
5. "Perfect" in casual usage (e.g., "perfect for summer") is LOW risk, not a
   violation in most contexts.
6. "Guaranteed" with specific conditions stated is LOWER risk than unconditional
   guarantees.
7. "Treat yourself" is an idiomatic expression meaning "indulge"; it is NOT a
   medical claim.
8. Pay close attention to compound words: "best-selling" ≠ "best",
   "top-rated" as a factual claim ≠ "top-rated" as unverifiable superlative.

REASONING METHOD:
For each flag, follow a 3-step chain-of-thought:
  Step 1: Identify the usage pattern (how is the term used in context?)
  Step 2: Apply the most relevant rule from above
  Step 3: Give your verdict (TRUE VIOLATION or FALSE POSITIVE) with risk level

""" + FEW_SHOT_EXAMPLES + """

OUTPUT FORMAT — respond with ONLY valid JSON, no markdown fences:
{
  "analyses": [
    {
      "original_text": "<the flagged segment in context>",
      "is_violation": true/false,
      "risk_level": "high" | "medium" | "low" | "none",
      "reasoning": "<follow the 3-step chain-of-thought as shown in examples>",
      "suggested_rewrite": "<rewrite if violation, empty string if safe>",
      "category": "superlative" | "medical" | "misleading" | "safe"
    }
  ],
  "overall_risk": "high" | "medium" | "low",
  "summary": "<2-3 sentence overall compliance summary>"
}
"""

# ── Model-as-Judge System Prompt (Week 6) ────────────────────────────────────

JUDGE_SYSTEM_PROMPT = """You are a senior compliance auditor reviewing the work of a junior analyst.
You will receive a marketing copy, the junior analyst's compliance analysis, and the
original keyword scanner flags.

Your job is to evaluate whether the junior analyst made CORRECT judgments for each flag.

For each analyzed flag, determine:
1. Did the analyst correctly identify violations vs. false positives?
2. Is the reasoning sound and well-justified?
3. Are the suggested rewrites appropriate (if applicable)?

Be especially critical of:
- FALSE NEGATIVES: the analyst marked something as safe when it should be a violation
- WEAK REASONING: the analyst gave the right answer but for wrong reasons
- OVER-CORRECTION: flagging safe idiomatic usage as violations

OUTPUT FORMAT — respond with ONLY valid JSON, no markdown fences:
{
  "verdicts": [
    {
      "flag_text": "<the flagged text being reviewed>",
      "original_decision": "violation" or "safe",
      "judge_agrees": true/false,
      "judge_reasoning": "<1-2 sentence explanation of agreement or disagreement>",
      "confidence": "high" | "medium" | "low"
    }
  ],
  "overall_quality": "excellent" | "good" | "fair" | "poor",
  "overall_notes": "<1-2 sentence summary of the analyst's performance>"
}
"""


def _build_user_prompt(full_text: str, flags: list[RegexFlag]) -> str:
    """Build the user message with the copy and flagged segments."""
    flag_descriptions = []
    for i, f in enumerate(flags, 1):
        # Extract context window around the match (±40 chars)
        start = max(0, f.start - 40)
        end = min(len(full_text), f.end + 40)
        context = full_text[start:end]
        flag_descriptions.append(
            f"  Flag {i}: term=\"{f.matched_text}\" | "
            f"category={f.category} | severity={f.severity}\n"
            f"  Context: \"...{context}...\""
        )

    flags_block = "\n".join(flag_descriptions) if flag_descriptions else "  (No flags from keyword scanner)"

    return f"""MARKETING COPY TO ANALYZE:
\"\"\"
{full_text}
\"\"\"

KEYWORD SCANNER FLAGS:
{flags_block}

Analyze each flag and return the JSON response."""


def _build_judge_prompt(full_text: str, flags: list[RegexFlag], analyses: list[LLMFlagAnalysis]) -> str:
    """Build the prompt for the Model-as-Judge."""
    analyses_json = []
    for a in analyses:
        analyses_json.append({
            "original_text": a.original_text,
            "is_violation": a.is_violation,
            "risk_level": a.risk_level,
            "reasoning": a.reasoning,
            "suggested_rewrite": a.suggested_rewrite,
            "category": a.category,
        })

    flag_descriptions = []
    for i, f in enumerate(flags, 1):
        flag_descriptions.append(
            f"  Flag {i}: term=\"{f.matched_text}\" | category={f.category} | severity={f.severity}"
        )

    return f"""MARKETING COPY:
\"\"\"
{full_text}
\"\"\"

KEYWORD SCANNER FLAGS:
{chr(10).join(flag_descriptions)}

JUNIOR ANALYST'S ANALYSIS:
{json.dumps(analyses_json, indent=2, ensure_ascii=False)}

Review each analysis and return your verdicts as JSON."""


def _compute_score(analyses: list[LLMFlagAnalysis]) -> float:
    """Deterministic score from LLM analysis results (not hallucinated)."""
    score = 100.0
    deductions = {"high": 20, "medium": 10, "low": 3, "none": 0}
    for a in analyses:
        if a.is_violation:
            score -= deductions.get(a.risk_level, 5)
    return max(score, 0.0)


def _run_judge(
    full_text: str,
    flags: list[RegexFlag],
    analyses: list[LLMFlagAnalysis],
    api_key: str | None,
    judge_model_name: str,
) -> tuple[list[JudgeVerdict], float]:
    """Run Model-as-Judge to evaluate the primary model's output."""
    genai.configure(api_key=api_key or os.getenv("GOOGLE_API_KEY"))

    judge_model = genai.GenerativeModel(
        model_name=judge_model_name,
        system_instruction=JUDGE_SYSTEM_PROMPT,
        generation_config={
            "response_mime_type": "application/json",
            "temperature": 0.0,  # deterministic judge
        }
    )

    try:
        judge_prompt = _build_judge_prompt(full_text, flags, analyses)
        response = judge_model.generate_content(judge_prompt)
        judge_data = json.loads(response.text)
    except Exception:
        return [], -1.0

    verdicts = []
    for item in judge_data.get("verdicts", []):
        verdicts.append(
            JudgeVerdict(
                flag_text=item.get("flag_text", ""),
                original_decision=item.get("original_decision", ""),
                judge_agrees=item.get("judge_agrees", True),
                judge_reasoning=item.get("judge_reasoning", ""),
                confidence=item.get("confidence", "medium"),
            )
        )

    if verdicts:
        agreement_rate = sum(1 for v in verdicts if v.judge_agrees) / len(verdicts)
    else:
        agreement_rate = -1.0

    return verdicts, agreement_rate


def run_llm_engine(
    text: str,
    api_key: str | None = None,
    model_name: str = "gemini-2.5-flash", # Default recommendation: flash (fast and cost-effective)
    platform: str = "General",
    enable_judge: bool = False,
    judge_model_name: str = "gemini-2.5-pro",
) -> LLMResult:
    """
    Compliance audit engine using Google Gemini API.

    Args:
        enable_judge: Whether to enable Model-as-Judge (Review results with a stronger model)
        judge_model_name: Model used for the Judge (defaults to gemini-2.5-pro)
    """
    # Step 1 — keyword discovery (remains unchanged)
    baseline = run_baseline(text)

    if not baseline.flags:
        return LLMResult(
            analyses=[],
            overall_risk="low",
            compliance_score=100.0,
            summary="No potential violations detected by the keyword scanner. The copy appears compliant.",
        )

    # Step 2 — Configure Google AI
    genai.configure(api_key=api_key or os.getenv("GOOGLE_API_KEY"))

    # Platform Context
    platform_note = f"\nPLATFORM CONTEXT: The copy is intended for {platform}.\n" if platform != "General" else ""

    # Initialize model with system instruction and JSON output format
    model = genai.GenerativeModel(
        model_name=model_name,
        system_instruction=SYSTEM_PROMPT + platform_note,
        generation_config={
            "response_mime_type": "application/json",
            "temperature": 0.1,
        }
    )

    try:
        user_content = _build_user_prompt(text, baseline.flags)
        response = model.generate_content(user_content)
        data = json.loads(response.text)

    except Exception as e:
        # Fallback: Logic same as original code
        return LLMResult(
            analyses=[
                LLMFlagAnalysis(
                    original_text=f.matched_text,
                    is_violation=True,
                    risk_level=f.severity,
                    reasoning=f"Gemini analysis failed ({e}); defaulting to regex severity.",
                    suggested_rewrite="",
                    category=f.category,
                )
                for f in baseline.flags
            ],
            overall_risk="high" if any(f.severity == "high" for f in baseline.flags) else "medium",
            compliance_score=baseline.score,
            summary=f"Gemini analysis unavailable. Error: {e}",
        )

    # Step 3 — Parse and score (remains unchanged)
    analyses = []
    for item in data.get("analyses", []):
        analyses.append(
            LLMFlagAnalysis(
                original_text=item.get("original_text", ""),
                is_violation=item.get("is_violation", True),
                risk_level=item.get("risk_level", "medium"),
                reasoning=item.get("reasoning", ""),
                suggested_rewrite=item.get("suggested_rewrite", ""),
                category=item.get("category", "unknown"),
            )
        )

    score = _compute_score(analyses)
    overall = data.get("overall_risk", "medium")
    summary = data.get("summary", "")

    result = LLMResult(
        analyses=analyses,
        overall_risk=overall,
        compliance_score=score,
        summary=summary,
    )

    # Step 4 — Model-as-Judge (Self-Correction Logic)
    # Step 4 — Model-as-Judge (Self-Correction Logic)
    if enable_judge and analyses:
        # 1. Run the Senior Auditor review
        verdicts, rate = _run_judge(text, baseline.flags, analyses, api_key, judge_model_name)
        result.judge_verdicts = verdicts
        result.judge_agreement_rate = rate
        
        # 2. If the Judge disagrees with HIGH confidence, override the primary model
        for i, verdict in enumerate(verdicts):
            if not verdict.judge_agrees and verdict.confidence in ["high"]:
                # Flip the boolean: if original was 'safe', it's now a violation
                analyses[i].is_violation = (verdict.original_decision == "safe")
                
                # Update reasoning to show the override
                analyses[i].reasoning += f" [JUDGE OVERRIDE: {verdict.judge_reasoning}]"
                
        # 3. Recalculate the final score based on corrected analyses
        result.compliance_score = _compute_score(analyses)
        
        # 4. Update overall risk if the Judge found high-risk violations
        if any(a.is_violation and a.risk_level == "high" for a in analyses):
            result.overall_risk = "high"

    return result