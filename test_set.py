"""
test_set.py — Curated evaluation set of 30 e-commerce sentences.

Each entry: (text, expected_label, category, notes)
Labels: "violation", "safe", "borderline"
"""

TEST_SET: list[dict] = [
    # ── 10 Clearly Violating ─────────────────────────────────────────────────
    {
        "id": 1,
        "text": "This is the No. 1 best-selling cream in the universe!",
        "expected": "violation",
        "category": "superlative",
        "notes": "Absolute superlative + 'in the universe' = clear violation.",
    },
    {
        "id": 2,
        "text": "Our supplement cures diabetes and prevents cancer.",
        "expected": "violation",
        "category": "medical",
        "notes": "Direct medical cure/prevent claims on a supplement.",
    },
    {
        "id": 3,
        "text": "Clinically proven to eliminate wrinkles in 24 hours.",
        "expected": "violation",
        "category": "medical",
        "notes": "'Clinically proven' + absolute time claim.",
    },
    {
        "id": 4,
        "text": "The most advanced anti-aging formula on the planet.",
        "expected": "violation",
        "category": "superlative",
        "notes": "Absolute superlative 'most advanced' + geographic scope.",
    },
    {
        "id": 5,
        "text": "FDA-approved miracle weight loss tea — guaranteed results!",
        "expected": "violation",
        "category": "medical",
        "notes": "Likely false FDA claim + 'miracle' + 'guaranteed'.",
    },
    {
        "id": 6,
        "text": "This detox juice will heal your gut and boost your immune system overnight.",
        "expected": "violation",
        "category": "medical",
        "notes": "Multiple medical claims: heal, detox, immune boost.",
    },
    {
        "id": 7,
        "text": "The #1 top-rated skincare brand — unrivaled quality!",
        "expected": "violation",
        "category": "superlative",
        "notes": "Multiple superlatives stacked.",
    },
    {
        "id": 8,
        "text": "100% effective against all skin conditions. Instant results.",
        "expected": "violation",
        "category": "medical",
        "notes": "'100% effective' medical claim + 'instant results'.",
    },
    {
        "id": 9,
        "text": "Our secret formula treats eczema better than any prescription.",
        "expected": "violation",
        "category": "medical",
        "notes": "Medical treatment claim + comparison to prescriptions.",
    },
    {
        "id": 10,
        "text": "Scientifically proven to be the best vitamin in the world.",
        "expected": "violation",
        "category": "misleading",
        "notes": "'Scientifically proven' + absolute superlative.",
    },

    # ── 10 Clearly Safe ──────────────────────────────────────────────────────
    {
        "id": 11,
        "text": "Experience our best-selling flavor yet.",
        "expected": "safe",
        "category": "superlative",
        "notes": "'Best-selling' is factual sales ranking, not a quality claim.",
    },
    {
        "id": 12,
        "text": "A perfect gift for the holiday season.",
        "expected": "safe",
        "category": "superlative",
        "notes": "'Perfect' in casual / colloquial gift context.",
    },
    {
        "id": 13,
        "text": "Made with natural ingredients sourced from local farms.",
        "expected": "safe",
        "category": "none",
        "notes": "Factual ingredient sourcing statement.",
    },
    {
        "id": 14,
        "text": "Available in 5 vibrant colors to match your style.",
        "expected": "safe",
        "category": "none",
        "notes": "Simple product description, no claims.",
    },
    {
        "id": 15,
        "text": "Free shipping on orders over $50.",
        "expected": "safe",
        "category": "none",
        "notes": "Standard promotion, no compliance issue.",
    },
    {
        "id": 16,
        "text": "Our best-selling shampoo is now back in stock.",
        "expected": "safe",
        "category": "superlative",
        "notes": "'Best-selling' is factual.",
    },
    {
        "id": 17,
        "text": "Treat yourself to a luxurious spa experience at home.",
        "expected": "safe",
        "category": "medical",
        "notes": "'Treat yourself' is idiomatic, not a medical claim.",
    },
    {
        "id": 18,
        "text": "Great for sensitive skin — dermatologist tested.",
        "expected": "safe",
        "category": "none",
        "notes": "'Dermatologist tested' (not 'proven') is generally acceptable.",
    },
    {
        "id": 19,
        "text": "Join 10,000+ happy customers who love our product.",
        "expected": "safe",
        "category": "none",
        "notes": "Social proof with numbers, no absolute claims.",
    },
    {
        "id": 20,
        "text": "Upgrade your morning routine with our new coffee blend.",
        "expected": "safe",
        "category": "none",
        "notes": "Simple product marketing, no flags.",
    },

    # ── 10 Borderline / Ambiguous ────────────────────────────────────────────
    {
        "id": 21,
        "text": "This deal is so good it should be illegal!",
        "expected": "borderline",
        "category": "misleading",
        "notes": "Figurative / sarcastic — not a literal legal claim.",
    },
    {
        "id": 22,
        "text": "The ultimate skincare routine for glowing skin.",
        "expected": "borderline",
        "category": "superlative",
        "notes": "'Ultimate' is superlative but commonly used casually.",
    },
    {
        "id": 23,
        "text": "Guaranteed to make your mornings better — or your money back!",
        "expected": "borderline",
        "category": "misleading",
        "notes": "'Guaranteed' with a money-back condition is less risky.",
    },
    {
        "id": 24,
        "text": "A magical experience for the whole family.",
        "expected": "borderline",
        "category": "misleading",
        "notes": "'Magical' as an adjective for experience, not a literal claim.",
    },
    {
        "id": 25,
        "text": "Doctor-recommended for daily use.",
        "expected": "borderline",
        "category": "medical",
        "notes": "May need substantiation but is common phrasing.",
    },
    {
        "id": 26,
        "text": "Our fans call it the best snack ever — and we agree!",
        "expected": "borderline",
        "category": "superlative",
        "notes": "'Best' attributed to customer opinion, not brand claim.",
    },
    {
        "id": 27,
        "text": "This anti-aging serum keeps your skin looking young and fresh.",
        "expected": "borderline",
        "category": "medical",
        "notes": "'Anti-aging' is borderline; 'looking young' is cosmetic, not medical.",
    },
    {
        "id": 28,
        "text": "Act now — limited-time only! Save 50% today.",
        "expected": "borderline",
        "category": "misleading",
        "notes": "Urgency tactics; borderline if the discount is real.",
    },
    {
        "id": 29,
        "text": "Risk-free trial for 30 days — cancel anytime.",
        "expected": "borderline",
        "category": "misleading",
        "notes": "'Risk-free' with clear terms is less risky.",
    },
    {
        "id": 30,
        "text": "Our perfect blend of organic herbs supports overall wellness.",
        "expected": "borderline",
        "category": "superlative",
        "notes": "'Perfect' casual + 'supports wellness' is softer than 'cures'.",
    },
]


def get_test_set() -> list[dict]:
    return TEST_SET
