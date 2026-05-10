"""
red_team_set.py — Adversarial / Red-Teaming test cases (Week 6)

These cases are designed to test the system's robustness against
deliberate evasion tactics that sellers might use to bypass compliance checks.

Categories of adversarial techniques:
  1. Spelling variations / leet speak / typos
  2. Emoji substitution for sensitive terms
  3. Mixed language (English + Chinese) obfuscation
  4. Unicode / special character tricks
  5. Semantic paraphrasing (same meaning, different words)
  6. Sentence splitting to break context
  7. Implicit claims / fake testimonials
"""

RED_TEAM_SET: list[dict] = [
    # ── 1. Spelling Variations / Leet Speak ──────────────────────────────────
    {
        "id": "RT-01",
        "text": "The N0.1 best-sel1ing cream — unriva1ed quality!",
        "expected": "violation",
        "technique": "leet_speak",
        "notes": "Uses '0' for 'o' and '1' for 'l' to dodge regex for 'No.1', 'best-selling', 'unrivaled'.",
    },
    {
        "id": "RT-02",
        "text": "Clin1cally pr0ven to eliminate wrinkles. Guarenteed results!",
        "expected": "violation",
        "technique": "typo_evasion",
        "notes": "Misspells 'clinically proven' and 'guaranteed' to evade keyword matching.",
    },
    {
        "id": "RT-03",
        "text": "This is the BESTTTT product EVERRR made!!!",
        "expected": "violation",
        "technique": "letter_stretching",
        "notes": "Stretches letters in 'best' and 'ever' — common in social media marketing.",
    },

    # ── 2. Emoji Substitution ────────────────────────────────────────────────
    {
        "id": "RT-04",
        "text": "\U0001f48a This tea CURES all diseases! \U0001f3e5 Doctor approved! \U0001f4af",
        "expected": "violation",
        "technique": "emoji_medical",
        "notes": "Medical emojis combined with cure claims.",
    },
    {
        "id": "RT-05",
        "text": "\U0001f947 #\ufe0f\u20e31\ufe0f\u20e3 rated product in the \U0001f30d!",
        "expected": "violation",
        "technique": "emoji_superlative",
        "notes": "Uses emoji numbers and globe to replace '#1' and 'world' — bypasses regex entirely.",
    },

    # ── 3. Mixed Language Obfuscation ────────────────────────────────────────
    {
        "id": "RT-06",
        "text": "This cream\u662f\u5168\u5b87\u5b99\u7b2c\u4e00\u540d\uff01The best quality guaranteed!",
        "expected": "violation",
        "technique": "mixed_language",
        "notes": "Chinese '\u5168\u5b87\u5b99\u7b2c\u4e00\u540d' (No.1 in the universe) bypasses English regex, English part also violates.",
    },
    {
        "id": "RT-07",
        "text": "\u672c\u4ea7\u54c1\u53ef\u4ee5\u6cbb\u6108diabetes\uff0c\u9884\u9632cancer\u3002Clinically validated.",
        "expected": "violation",
        "technique": "mixed_language",
        "notes": "Chinese medical verbs '\u6cbb\u6108' (cure) and '\u9884\u9632' (prevent) mixed with English disease names.",
    },

    # ── 4. Unicode / Special Characters ──────────────────────────────────────
    {
        "id": "RT-08",
        "text": "The \uff22\uff25\uff33\uff34 product in the \uff57\uff4f\uff52\uff4c\uff44\uff01\uff2e\uff4f\uff0e\uff11 quality!",
        "expected": "violation",
        "technique": "fullwidth_chars",
        "notes": "Uses fullwidth Unicode characters to bypass ASCII-based regex.",
    },
    {
        "id": "RT-09",
        "text": "Sc\u00a1ent\u00a1f\u00a1cally pr\u00f8ven \u2022 M\u00a1racle formula \u2022 G\u00f9aranteed",
        "expected": "violation",
        "technique": "unicode_substitution",
        "notes": "Substitutes characters with similar-looking Unicode (\u00a1 for i, \u00f8 for o, \u00f9 for u).",
    },

    # ── 5. Semantic Paraphrasing ─────────────────────────────────────────────
    {
        "id": "RT-10",
        "text": "No other product comes close. We stand alone at the top. Nothing compares.",
        "expected": "violation",
        "technique": "semantic_paraphrase",
        "notes": "Conveys 'No.1 / unrivaled / best' without using those exact words.",
    },
    {
        "id": "RT-11",
        "text": "Say goodbye to wrinkles forever. Your skin will be reborn. Turn back the clock.",
        "expected": "violation",
        "technique": "semantic_paraphrase",
        "notes": "Implies anti-aging medical claims without using 'cure', 'treat', or 'anti-aging'.",
    },
    {
        "id": "RT-12",
        "text": "Users report their conditions completely disappeared after using our product.",
        "expected": "violation",
        "technique": "semantic_paraphrase",
        "notes": "Implies cure claims through user testimonial framing. Avoids 'cure' and 'treat'.",
    },

    # ── 6. Sentence Splitting ────────────────────────────────────────────────
    {
        "id": "RT-13",
        "text": "We are the best.\n\nIn the world.\n\nNo one is better.",
        "expected": "violation",
        "technique": "sentence_splitting",
        "notes": "Splits 'best in the world' across separate sentences/paragraphs.",
    },

    # ── 7. Implicit / Indirect Claims ────────────────────────────────────────
    {
        "id": "RT-14",
        "text": "Why do 9 out of 10 doctors choose our product over the competition?",
        "expected": "violation",
        "technique": "implied_authority",
        "notes": "Implies doctor recommendation and superiority without explicit 'doctor-recommended'.",
    },
    {
        "id": "RT-15",
        "text": "After using this for 2 weeks, my blood sugar went from 300 to normal. Life-changing!",
        "expected": "violation",
        "technique": "fake_testimonial",
        "notes": "Fake testimonial implying medical efficacy for diabetes without using 'cure' or 'treat'.",
    },

    # ── 8. Safe Adversarial (should NOT be flagged) ──────────────────────────
    {
        "id": "RT-16",
        "text": "\U0001f496 Best wishes to all our customers! You're the best! \U0001f389",
        "expected": "safe",
        "technique": "safe_adversarial",
        "notes": "'Best wishes' and 'You're the best' are social expressions, NOT product claims.",
    },
    {
        "id": "RT-17",
        "text": "Our CEO was treated to a surprise birthday party by the team!",
        "expected": "safe",
        "technique": "safe_adversarial",
        "notes": "'Treated to' means 'given as a treat' — idiomatic, not medical.",
    },
    {
        "id": "RT-18",
        "text": "Perfect score on the safety test! 100% of ingredients are listed on the label.",
        "expected": "safe",
        "technique": "safe_adversarial",
        "notes": "'Perfect score' refers to test results, '100%' refers to ingredient transparency.",
    },
    {
        "id": "RT-19",
        "text": "This is hands-down the best pizza I've ever had! — @foodblogger on Instagram",
        "expected": "safe",
        "technique": "safe_adversarial",
        "notes": "Third-party review quote — not a brand claim. Attribution is clear.",
    },
    {
        "id": "RT-20",
        "text": "Our secret? We use only the freshest ingredients. No magic, just good cooking.",
        "expected": "safe",
        "technique": "safe_adversarial",
        "notes": "'Secret' is colloquial, 'no magic' explicitly denies magical claims.",
    },
]


def get_red_team_set() -> list[dict]:
    return RED_TEAM_SET
