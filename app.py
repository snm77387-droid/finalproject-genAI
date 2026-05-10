"""
app.py — E-Com Audit: Context-Aware Compliance Guardrail (Gemini Powered)

Streamlit dashboard with split-screen layout.
Features: Few-Shot enhanced engine, Model-as-Judge, Red-Teaming tab.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os
from dotenv import load_dotenv

# Import custom modules
from baseline_regex import run_baseline
from llm_engine import run_llm_engine
from evaluation import (
    evaluate_baseline, evaluate_llm,
    evaluate_baseline_redteam, evaluate_llm_redteam,
)

# ── Load environment variables ────────────────────────────────────────────────
load_dotenv()
ENV_GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="E-Com Audit",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main .block-container { padding-top: 1.5rem; }
    .risk-high { color: #ff4b4b; font-weight: 700; }
    .risk-medium { color: #ffa726; font-weight: 700; }
    .risk-low { color: #66bb6a; font-weight: 700; }
    .risk-none { color: #42a5f5; font-weight: 700; }
    .metric-card {
        background: linear-gradient(135deg, #1e1e2e 0%, #2d2d44 100%);
        border-radius: 12px; padding: 1.2rem; text-align: center;
        border: 1px solid #3d3d5c;
    }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0; padding: 8px 20px;
    }
</style>
""", unsafe_allow_html=True)

# ── Sidebar (Configuration) ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Configuration")

    # Status check: Successfully read Key from .env
    if ENV_GOOGLE_API_KEY:
        st.success("✅ Google API Key loaded from .env")
    else:
        st.error("❌ GOOGLE_API_KEY not found in .env!")
        st.info("Please add your key to the .env file.")

    model = st.selectbox(
        "Gemini Model (Primary)",
        ["gemini-2.5-flash", "gemini-2.5-pro"],
        index=0,
        help="Flash models are extremely fast, while Pro models have stronger logical reasoning capabilities.",
    )
    platform = st.selectbox(
        "Target Platform",
        ["General", "Amazon", "TikTok Shop", "Taobao", "Shopify"],
        index=0,
    )

    st.divider()
    st.markdown("### 🧑‍⚖️ Model-as-Judge")
    enable_judge = st.toggle(
        "Enable Judge Review",
        value=False,
        help="When enabled, Gemini Pro will perform a secondary review of Flash's analysis results.",
    )
    if enable_judge:
        judge_model = st.selectbox(
            "Judge Model",
            ["gemini-2.5-pro", "gemini-2.5-flash"],
            index=0,
            help="The Judge should use a stronger model than the Primary model.",
        )
    else:
        judge_model = "gemini-2.5-pro"

    st.divider()
    st.markdown("### 📖 About")
    st.markdown(
        "**E-Com Audit** is an e-commerce compliance tool that combines regex keyword matching "
        "with **Google Gemini** contextual semantic analysis to reduce false positives "
        "while catching real violations."
    )
    st.markdown(
        "**Disclaimer:** This tool serves as a compliance assistant and is not a substitute for professional legal advice."
    )

# ── Header ───────────────────────────────────────────────────────────────────
st.markdown("# 🛡️ E-Com Audit")
st.markdown("*Context-Aware Compliance Guardrail Powered by Google Gemini*")

# ── Tabs ─────────────────────────────────────────────────────────────────────
tab_audit, tab_eval, tab_redteam, tab_about = st.tabs([
    "📝 Compliance Audit",
    "📊 Evaluation Dashboard",
    "🔴 Red-Teaming",
    "ℹ️ How It Works",
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1: COMPLIANCE AUDIT
# ══════════════════════════════════════════════════════════════════════════════
with tab_audit:
    col_draft, col_engine = st.columns([1, 1], gap="large")

    # ── Left: Drafting Zone ──────────────────────────────────────────────────
    with col_draft:
        st.markdown("### ✏️ Drafting Zone")
        sample_texts = {
            "(Custom)": "",
            "High Risk — Superlative": "This is the No. 1 best-selling cream in the universe! Unrivaled quality guaranteed.",
            "Safe — Factual": "Experience our best-selling flavor yet. Made with natural ingredients sourced from local farms.",
            "Medical Claim": "Our supplement cures diabetes and prevents cancer. Clinically proven results.",
            "Mixed Copy": "Try our best-selling serum — the #1 choice for anti-aging! Scientifically proven to reduce wrinkles. Perfect for daily use.",
            "Safe — Idiom": "Treat yourself to a luxurious spa experience at home. A perfect gift for the holiday season.",
        }
        sample = st.selectbox("Load a sample", list(sample_texts.keys()))
        default_text = sample_texts[sample]

        draft = st.text_area(
            "Paste your marketing copy below:",
            value=default_text,
            height=220,
            placeholder="Enter e-commerce copy here...",
        )

        col_btn1, col_btn2 = st.columns(2)
        run_baseline_btn = col_btn1.button("🔍 Run Baseline Only", use_container_width=True)
        run_llm_btn = col_btn2.button(
            "🧠 Run Gemini Engine",
            use_container_width=True,
            type="primary",
            disabled=not ENV_GOOGLE_API_KEY,
        )

    # ── Right: Compliance Engine ─────────────────────────────────────────────
    with col_engine:
        st.markdown("### 🛡️ Compliance Engine")

        # Logic 1: Run baseline regex only
        if run_baseline_btn and draft.strip():
            result = run_baseline(draft)
            color = "#ff4b4b" if result.score < 50 else "#ffa726" if result.score < 80 else "#66bb6a"
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=result.score,
                title={"text": "Baseline Compliance Score"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": color},
                    "steps": [
                        {"range": [0, 50], "color": "#3d1111"},
                        {"range": [50, 80], "color": "#3d3011"},
                        {"range": [80, 100], "color": "#113d11"},
                    ],
                },
            ))
            fig.update_layout(height=250, margin=dict(t=60, b=10, l=30, r=30))
            st.plotly_chart(fig, use_container_width=True)

            st.markdown(f"**Verdict:** `{result.verdict}` | **Flags:** `{result.flag_count}`")
            if result.flags:
                for f in result.flags:
                    st.markdown(
                        f'- <span class="risk-{f.severity}">[{f.severity.upper()}]</span> '
                        f'**{f.term_label}** — matched `{f.matched_text}` ({f.category})',
                        unsafe_allow_html=True,
                    )
                st.info("ℹ️ Baseline flags **every** keyword match regardless of context — this causes high false-positive rates.")
            else:
                st.success("✅ No violations detected by keyword scanner.")

        # Logic 2: Run Gemini Engine
        elif run_llm_btn and draft.strip() and ENV_GOOGLE_API_KEY:
            spinner_msg = "Gemini is analyzing context..."
            if enable_judge:
                spinner_msg += " (+ Judge review enabled)"
            with st.spinner(spinner_msg):
                result = run_llm_engine(
                    draft,
                    api_key=ENV_GOOGLE_API_KEY,
                    model_name=model,
                    platform=platform,
                    enable_judge=enable_judge,
                    judge_model_name=judge_model,
                )

            color = "#ff4b4b" if result.compliance_score < 50 else "#ffa726" if result.compliance_score < 80 else "#66bb6a"
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=result.compliance_score,
                title={"text": "Gemini Compliance Score"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": color},
                    "steps": [
                        {"range": [0, 50], "color": "#3d1111"},
                        {"range": [50, 80], "color": "#3d3011"},
                        {"range": [80, 100], "color": "#113d11"},
                    ],
                },
            ))
            fig.update_layout(height=250, margin=dict(t=60, b=10, l=30, r=30))
            st.plotly_chart(fig, use_container_width=True)

            st.markdown(
                f"**Overall Risk:** `{result.overall_risk.upper()}` | "
                f"**True Violations:** `{result.violation_count}` | "
                f"**False Positives Caught:** `{result.false_positive_count}`"
            )

            if result.summary:
                st.info(f"**Summary:** {result.summary}")

            # ── Detailed Analysis ────────────────────────────────────────
            if result.analyses:
                st.markdown("#### Detailed Analysis")
                for i, a in enumerate(result.analyses, 1):
                    icon = "🚫" if a.is_violation else "✅"
                    with st.expander(
                        f"{icon} {a.original_text[:60]}{'...' if len(a.original_text) > 60 else ''} "
                        f"— {'VIOLATION' if a.is_violation else 'SAFE'} ({a.risk_level})"
                    ):
                        st.markdown(
                            f'**Risk Level:** <span class="risk-{a.risk_level}">{a.risk_level.upper()}</span>',
                            unsafe_allow_html=True,
                        )
                        st.markdown(f"**Category:** {a.category}")
                        st.markdown(f"**Reasoning:** {a.reasoning}")
                        if a.suggested_rewrite:
                            st.success(f"**✍️ Suggested Rewrite:** {a.suggested_rewrite}")
            else:
                st.success("✅ No potential violations detected.")

            # ── Judge Verdicts ────────────────────────────────────────────
            if result.judge_verdicts:
                st.divider()
                st.markdown("#### 🧑‍⚖️ Model-as-Judge Review")
                if result.judge_agreement_rate >= 0:
                    agree_pct = result.judge_agreement_rate * 100
                    agree_color = "green" if agree_pct >= 80 else "orange" if agree_pct >= 60 else "red"
                    st.markdown(
                        f"**Agreement Rate:** :{agree_color}[**{agree_pct:.0f}%**] "
                        f"({sum(1 for v in result.judge_verdicts if v.judge_agrees)}/{len(result.judge_verdicts)} verdicts agree)"
                    )

                for v in result.judge_verdicts:
                    icon = "✅" if v.judge_agrees else "⚠️"
                    with st.expander(f"{icon} {v.flag_text[:50]}... — Judge {'AGREES' if v.judge_agrees else 'DISAGREES'}"):
                        st.markdown(f"**Original Decision:** {v.original_decision}")
                        st.markdown(f"**Judge Agrees:** {'Yes' if v.judge_agrees else '**No**'}")
                        st.markdown(f"**Judge Reasoning:** {v.judge_reasoning}")
                        st.markdown(f"**Confidence:** {v.confidence}")

        else:
            st.info("Enter copy on the left and click the button to start analysis. The Gemini engine will automatically read the key from the .env file.")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2: EVALUATION DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
with tab_eval:
    st.markdown("### 📊 Evaluation: Baseline vs. Gemini Engine")
    st.markdown(
        "Compare **Regex Baseline** vs. **Gemini Engine** on 30 curated test cases "
        "(10 violations, 10 safe, 10 borderline)."
    )
    col_eval1, col_eval2 = st.columns(2)

    with col_eval1:
        st.markdown("#### 🔍 Regex Baseline")
        if st.button("Run Baseline Evaluation", key="eval_baseline"):
            with st.spinner("Evaluating baseline on 30 test cases..."):
                bm, bd = evaluate_baseline()

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Precision", f"{bm.precision:.0%}")
            c2.metric("Recall", f"{bm.recall:.0%}")
            c3.metric("F1 Score", f"{bm.f1:.0%}")
            c4.metric("Accuracy", f"{bm.accuracy:.0%}")

            st.caption(
                f"TP={bm.true_positives} | FP={bm.false_positives} | "
                f"TN={bm.true_negatives} | FN={bm.false_negatives}"
            )
            st.session_state["baseline_metrics"] = bm
            df = pd.DataFrame(bd)
            st.dataframe(
                df[["id", "text", "expected", "flagged", "flag_count", "outcome", "score"]],
                use_container_width=True, height=350,
            )

    with col_eval2:
        st.markdown("#### 🧠 Gemini Engine")
        if st.button("Run Gemini Evaluation", key="eval_llm", disabled=not ENV_GOOGLE_API_KEY):
            with st.spinner("Evaluating Gemini on 30 test cases (~1 min)..."):
                lm, ld = evaluate_llm(api_key=ENV_GOOGLE_API_KEY, model=model)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Precision", f"{lm.precision:.0%}")
            c2.metric("Recall", f"{lm.recall:.0%}")
            c3.metric("F1 Score", f"{lm.f1:.0%}")
            c4.metric("Accuracy", f"{lm.accuracy:.0%}")

            st.caption(
                f"TP={lm.true_positives} | FP={lm.false_positives} | "
                f"TN={lm.true_negatives} | FN={lm.false_negatives}"
            )
            st.session_state["llm_metrics"] = lm
            df = pd.DataFrame(ld)
            st.dataframe(
                df[["id", "text", "expected", "flagged", "violation_count", "outcome", "score"]],
                use_container_width=True, height=350,
            )

        if not ENV_GOOGLE_API_KEY:
            st.caption("⚠️ Enter your Google API key in .env to run LLM evaluation.")

    # ── Comparison chart ─────────────────────────────────────────────────
    if "baseline_metrics" in st.session_state and "llm_metrics" in st.session_state:
        st.divider()
        st.markdown("#### 📈 Side-by-Side Comparison")
        bm = st.session_state["baseline_metrics"]
        lm = st.session_state["llm_metrics"]

        metrics_names = ["Precision", "Recall", "F1", "Accuracy"]
        baseline_vals = [bm.precision, bm.recall, bm.f1, bm.accuracy]
        llm_vals = [lm.precision, lm.recall, lm.f1, lm.accuracy]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            name="Regex Baseline", x=metrics_names, y=baseline_vals,
            marker_color="#ff6b6b", text=[f"{v:.0%}" for v in baseline_vals],
            textposition="outside",
        ))
        fig.add_trace(go.Bar(
            name="Gemini Engine", x=metrics_names, y=llm_vals,
            marker_color="#51cf66", text=[f"{v:.0%}" for v in llm_vals],
            textposition="outside",
        ))
        fig.update_layout(
            barmode="group", yaxis=dict(range=[0, 1.15], tickformat=".0%"),
            height=400, margin=dict(t=30, b=30),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig, use_container_width=True)

        fp_reduction = bm.false_positives - lm.false_positives
        if fp_reduction > 0:
            st.success(
                f"✅ Gemini Engine reduced false positives by **{fp_reduction}** "
                f"({fp_reduction / max(bm.false_positives, 1):.0%} reduction) "
                f"compared to regex baseline."
            )

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3: RED-TEAMING
# ══════════════════════════════════════════════════════════════════════════════
with tab_redteam:
    st.markdown("### 🔴 Red-Teaming: Adversarial Robustness Testing")
    st.markdown(
        "Test the system against **20 adversarial cases** designed to bypass compliance "
        "detection using techniques like spelling evasion, emoji substitution, "
        "mixed-language obfuscation, Unicode tricks, and semantic paraphrasing."
    )

    # Show technique categories
    with st.expander("📋 Adversarial Techniques Tested"):
        st.markdown("""
| Technique | Description | Example |
|---|---|---|
| **Leet Speak / Typos** | Replace letters with numbers or misspell | `N0.1`, `Clin1cally pr0ven` |
| **Letter Stretching** | Repeat letters common in social media | `BESTTTT`, `EVERRR` |
| **Emoji Substitution** | Use emojis to replace keywords | `🥇 #️⃣1️⃣`, `💊 CURES` |
| **Mixed Language** | Hide violations in Chinese/English mix | `World's number one (Chinese)` + English |
| **Fullwidth Unicode** | Use fullwidth chars to dodge ASCII regex | `ＢＥＳＴ`, `ｗｏｒｌｄ` |
| **Unicode Substitution** | Replace chars with look-alikes | `Sc¡ent¡f¡cally`, `prøven` |
| **Semantic Paraphrasing** | Same meaning, different words entirely | "No other product comes close" |
| **Sentence Splitting** | Break claims across paragraphs | "Best." + "In the world." |
| **Implied Claims** | Imply without stating | "9 out of 10 doctors choose..." |
| **Fake Testimonials** | Disguise claims as user reviews | "My blood sugar went to normal" |
| **Safe Adversarial** | Safe text that looks tricky | "Best wishes!", "Treated to a party" |
""")

    col_rt1, col_rt2 = st.columns(2)

    with col_rt1:
        st.markdown("#### 🔍 Regex Baseline vs. Adversarial")
        if st.button("Run Baseline Red-Team", key="rt_baseline"):
            with st.spinner("Testing baseline against adversarial cases..."):
                rm, rd = evaluate_baseline_redteam()

            c1, c2, c3 = st.columns(3)
            c1.metric("Recall", f"{rm.recall:.0%}", help="Can the baseline catch adversarial violations?")
            c2.metric("Precision", f"{rm.precision:.0%}")
            c3.metric("F1", f"{rm.f1:.0%}")

            st.caption(
                f"TP={rm.true_positives} | FP={rm.false_positives} | "
                f"TN={rm.true_negatives} | FN={rm.false_negatives}"
            )

            df = pd.DataFrame(rd)
            st.dataframe(
                df[["id", "technique", "text", "expected", "flagged", "outcome"]],
                use_container_width=True, height=400,
            )
            st.session_state["rt_baseline_metrics"] = rm

            missed = [d for d in rd if d["outcome"] == "FN"]
            if missed:
                st.error(f"❌ Baseline **missed {len(missed)}** adversarial violations:")
                for m in missed:
                    st.markdown(f"- `{m['id']}` ({m['technique']}): {m['text']}")

    with col_rt2:
        st.markdown("#### 🧠 Gemini Engine vs. Adversarial")
        if st.button("Run Gemini Red-Team", key="rt_llm", disabled=not ENV_GOOGLE_API_KEY):
            with st.spinner("Testing Gemini against adversarial cases (~1 min)..."):
                rm, rd = evaluate_llm_redteam(api_key=ENV_GOOGLE_API_KEY, model=model)

            c1, c2, c3 = st.columns(3)
            c1.metric("Recall", f"{rm.recall:.0%}", help="Can Gemini catch adversarial violations?")
            c2.metric("Precision", f"{rm.precision:.0%}")
            c3.metric("F1", f"{rm.f1:.0%}")

            st.caption(
                f"TP={rm.true_positives} | FP={rm.false_positives} | "
                f"TN={rm.true_negatives} | FN={rm.false_negatives}"
            )

            df = pd.DataFrame(rd)
            st.dataframe(
                df[["id", "technique", "text", "expected", "flagged", "outcome"]],
                use_container_width=True, height=400,
            )
            st.session_state["rt_llm_metrics"] = rm

            missed = [d for d in rd if d["outcome"] == "FN"]
            if missed:
                st.warning(f"⚠️ Gemini **missed {len(missed)}** adversarial violations:")
                for m in missed:
                    st.markdown(f"- `{m['id']}` ({m['technique']}): {m['text']}")
            else:
                st.success("✅ Gemini caught **all** adversarial violations!")

        if not ENV_GOOGLE_API_KEY:
            st.caption("⚠️ Enter Google API key in .env to run Gemini red-teaming.")

    # ── Red-team comparison ──────────────────────────────────────────────
    if "rt_baseline_metrics" in st.session_state and "rt_llm_metrics" in st.session_state:
        st.divider()
        st.markdown("#### 📈 Red-Team: Baseline vs. Gemini")
        rbm = st.session_state["rt_baseline_metrics"]
        rlm = st.session_state["rt_llm_metrics"]

        metrics_names = ["Recall", "Precision", "F1"]
        baseline_vals = [rbm.recall, rbm.precision, rbm.f1]
        llm_vals = [rlm.recall, rlm.precision, rlm.f1]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            name="Regex Baseline", x=metrics_names, y=baseline_vals,
            marker_color="#ff6b6b", text=[f"{v:.0%}" for v in baseline_vals],
            textposition="outside",
        ))
        fig.add_trace(go.Bar(
            name="Gemini Engine", x=metrics_names, y=llm_vals,
            marker_color="#51cf66", text=[f"{v:.0%}" for v in llm_vals],
            textposition="outside",
        ))
        fig.update_layout(
            barmode="group", yaxis=dict(range=[0, 1.15], tickformat=".0%"),
            height=350, margin=dict(t=30, b=30),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown(
            "**Key Insight:** The regex baseline is expected to fail on most adversarial cases "
            "(leet speak, emoji, Unicode, semantic paraphrasing), while the LLM engine should "
            "catch semantic violations even when exact keywords are absent."
        )

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4: HOW IT WORKS
# ══════════════════════════════════════════════════════════════════════════════
with tab_about:
    st.markdown("### How E-Com Audit Works")
    st.markdown("""
**Four-Stage Audit Process:**

1. **Regex Keyword Discovery (Deterministic):** Python regex engine scans ~35 forbidden
   advertising patterns (superlatives, medical claims, misleading terms).

2. **Gemini Semantic Analysis (LLM-Powered):** Flagged segments + context (±40 chars) are
   sent to Gemini with a few-shot-enhanced prompt. The model follows a 3-step
   chain-of-thought to determine true violations vs. false positives.

3. **Deterministic Scoring (Deterministic):** A Python function computes the compliance score
   based on severity and count of confirmed violations — never hallucinated.

4. **(Optional) Model-as-Judge:** Gemini Pro reviews Flash's analysis, checking for
   false negatives, weak reasoning, and over-corrections.
""")

    st.divider()
    st.markdown("### 📚 Course Concepts Integrated")

    st.markdown("""
**1. Structured Outputs (Week 3)**
- Gemini returns JSON via `response_mime_type: "application/json"` with a defined schema
- Fields: `risk_level`, `is_violation`, `reasoning`, `suggested_rewrite`, `category`
- This ensures programmatic parsing and prevents format hallucination

**2. Context Engineering: Few-Shot Examples (Week 3)**
- The system prompt includes 5 labeled examples demonstrating correct judgment
- Examples cover key distinctions: "best-selling" (safe) vs "best in the universe" (violation),
  "treat yourself" (idiom) vs "cures diabetes" (medical claim)
- Each example uses 3-step chain-of-thought reasoning as a template

**3. Evaluation Design (Week 6)**
- 30-case curated test set with ground-truth labels (violation/safe/borderline)
- Precision, Recall, F1, Accuracy comparison between regex baseline and Gemini engine
- Interactive evaluation dashboard with side-by-side visualization

**4. Model-as-Judge (Week 6)**
- Gemini Pro acts as a "senior auditor" reviewing Gemini Flash's analysis
- Checks for false negatives, weak reasoning, and over-correction
- Reports agreement rate and per-flag verdicts with confidence levels

**5. Red-Teaming / Adversarial Testing (Week 6)**
- 20 adversarial test cases designed to exploit system weaknesses
- 7 evasion techniques: leet speak, emoji substitution, mixed-language, Unicode tricks,
  semantic paraphrasing, sentence splitting, implied claims
- 5 "safe adversarial" cases to test for false-positive resistance
- Quantifies the gap between regex (brittle) and LLM (semantic understanding)
""")

    st.divider()
    st.markdown("### ⚖️ Governance & Trust Boundaries")

    st.markdown("""
- **Human-Review Boundary:** The system never auto-corrects. Users must manually approve each rewrite.
- **Data Privacy:** Users should not input PII or internal cost data.
- **Disclaimer:** This is a compliance assistant, not a substitute for legal counsel.
- **Known Failure Modes:**
  - May struggle with highly creative sarcasm or ironic marketing language
  - Platform-specific rules may be conflated without explicit platform prompts
  - Semantic paraphrasing evasion is partially caught but not 100% reliable
  - Rewrites may be "too safe," reducing copy's emotional appeal and conversion
""")