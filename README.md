# 🛡️ E-Com Audit: Context-Aware Compliance Guardrail

A GenAI-powered compliance checker for e-commerce marketing copy that reduces false positives compared to traditional keyword blockers while catching real advertising violations.

## The Problem

E-commerce sellers on Amazon, TikTok Shop, and Taobao risk product de-listing and store penalties from prohibited advertising claims. Traditional regex-based keyword blockers flag **every** instance of terms like "best" or "No. 1" — even when used in perfectly legal contexts like "our best-selling flavor." This leads to high false-positive rates that waste time on manual review or over-sanitize creative copy.

## The Solution

E-Com Audit combines **deterministic keyword discovery** (regex) with **LLM contextual analysis** (Google Gemini) to distinguish true violations from safe usage. The system:

1. **Scans** the copy with ~35 regex patterns across superlatives, medical claims, and misleading terms
2. **Analyzes** each flagged segment in context using Gemini with few-shot examples and chain-of-thought reasoning
3. **Scores** compliance deterministically (not hallucinated) based on confirmed violations
4. **Suggests** rewrites that preserve marketing intent while removing violations
5. **(Optional) Judge Review** — Gemini Pro reviews Gemini Flash's analysis for quality assurance

## Quick Start

```bash
# Clone the repository
git clone <repo-url>
cd ecom-audit

# Install dependencies
pip install -r requirements.txt

# Set your Google API key
cp .env.example .env
# Edit .env and add: GOOGLE_API_KEY=your-key-here

# Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`. The **regex baseline** works without an API key. The **Gemini engine** requires a Google API key in the `.env` file.

## Project Structure

```
ecom-audit/
├── app.py               # Streamlit dashboard (main entry point)
├── baseline_regex.py    # Status-quo regex keyword blocker (baseline)
├── llm_engine.py        # Gemini-powered contextual engine + Model-as-Judge
├── evaluation.py        # Precision/Recall evaluation (standard + red-team)
├── test_set.py          # 30 labeled standard test cases
├── red_team_set.py      # 20 adversarial red-teaming test cases
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variable template
├── .gitignore
└── README.md
```

## Architecture

```
User Input (marketing copy)
        │
        ▼
┌─────────────────────────┐
│  Stage 1: Keyword        │  ← Python regex engine (~35 patterns)
│  Discovery               │    Returns: matched terms, severity, positions
│  (Deterministic)         │
└────────────┬────────────┘
             │ flagged segments + context (±40 chars)
             ▼
┌─────────────────────────┐
│  Stage 2: Contextual     │  ← Gemini 1.5 Flash (temp=0.1, JSON mode)
│  Analysis                │    Few-shot examples + chain-of-thought
│  (LLM-Powered)           │    Returns: is_violation, reasoning, rewrite
└────────────┬────────────┘
             │ confirmed violations
             ▼
┌─────────────────────────┐
│  Stage 3: Risk Scorer    │  ← Python function (deterministic)
│  (Deterministic)         │    Returns: compliance score 0-100
└────────────┬────────────┘
             │ (optional)
             ▼
┌─────────────────────────┐
│  Stage 4: Model-as-Judge │  ← Gemini 1.5 Pro (temp=0.0)
│  (LLM Quality Review)    │    Returns: agreement rate, per-flag verdicts
└─────────────────────────┘
```

## Course Concepts Integrated

### 1. Structured Outputs (Week 3)
The LLM returns JSON via Gemini's `response_mime_type: "application/json"` with a defined schema including `risk_level`, `is_violation`, `reasoning`, and `suggested_rewrite`. This ensures programmatic parsing and prevents format hallucination.

### 2. Context Engineering: Few-Shot Examples (Week 3)
The system prompt includes 5 labeled examples demonstrating correct judgment for key distinctions:
- "best-selling" (safe factual usage) vs "best in the universe" (prohibited superlative)
- "treat yourself" (safe idiom) vs "treats eczema" (medical claim)
- Sarcastic language ("so good it should be illegal") as false positives

Each example follows a 3-step chain-of-thought: identify usage pattern → apply relevant rule → give verdict.

### 3. Evaluation Design (Week 6)
A 30-case curated test set with ground-truth labels enables Precision/Recall/F1 comparison between the regex baseline and the Gemini engine. The evaluation dashboard visualizes the improvement with interactive charts.

### 4. Model-as-Judge (Week 6)
Gemini Pro acts as a "senior auditor" reviewing Gemini Flash's compliance analysis. It checks for:
- **False negatives:** analyst marked something safe that should be a violation
- **Weak reasoning:** right answer but wrong justification
- **Over-correction:** flagging safe idiomatic usage as violations

Reports per-flag agreement/disagreement with confidence levels.

### 5. Red-Teaming / Adversarial Testing (Week 6)
20 adversarial test cases designed to exploit system weaknesses across 7 evasion techniques:

| Technique | Description |
|---|---|
| Leet Speak / Typos | `N0.1`, `Clin1cally pr0ven` |
| Letter Stretching | `BESTTTT EVERRR` |
| Emoji Substitution | `🥇 #️⃣1️⃣ rated` |
| Mixed Language | `全宇宙第一名` + English |
| Fullwidth Unicode | `ＢＥＳＴ in the ｗｏｒｌｄ` |
| Semantic Paraphrasing | "No other product comes close" |
| Implied Claims | "9 out of 10 doctors choose..." |

Plus 5 "safe adversarial" cases to test false-positive resistance.

## Evaluation

### Standard Test Set (30 cases)
- **10 Clearly Violating** (medical claims, absolute superlatives)
- **10 Clearly Safe** (factual usage, standard marketing)
- **10 Borderline/Ambiguous** (sarcasm, qualified claims, casual usage)

### Adversarial Test Set (20 cases)
- **15 Adversarial Violations** (should be caught despite evasion)
- **5 Safe Adversarial** (tricky but safe — should NOT be flagged)

Run evaluations from the app tabs, or standalone:

```bash
python evaluation.py
```

## Governance & Trust Boundaries

- **Human-Review Boundary:** The system never auto-corrects. Users must approve each rewrite.
- **Data Privacy:** No PII or internal data should be entered. All processing uses synthetic examples.
- **Disclaimer:** This is a compliance assistant, not a substitute for legal counsel.
- **Known Limitations:**
  - May misinterpret highly creative sarcasm/ironic marketing language
  - Platform-specific rules may be conflated without explicit platform prompts
  - Semantic paraphrasing evasion is partially caught but not 100% reliable
  - Rewrites may be "too safe," reducing copy's emotional appeal

## API Costs

The app uses `gemini-1.5-flash` by default (free tier available). A full 30-case evaluation costs approximately $0.01-0.03. Enabling Model-as-Judge (Gemini Pro) adds ~$0.02-0.05 per evaluation run.

## License

MIT
# finalproject-genAI
