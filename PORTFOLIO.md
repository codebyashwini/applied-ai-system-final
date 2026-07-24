# 🎵 VibeMatch: Portfolio Entry

## Project Link

**GitHub Repository:** [VibeMatch - AI-Powered Music Recommender System](https://github.com/awini/applied-ai-system-final)

**Live Deployment:** Interactive Streamlit app (see Setup Instructions in README)

---

## What This Project Says About Me as an AI Engineer

**I build transparent, testable AI systems that fail gracefully.**

VibeMatch isn't just a recommender—it's a case study in how algorithms embed bias invisibly. I designed the system to *discover* its own failures: through stress testing edge cases (classical + high energy), I found that the weighting scheme systematically excludes users with non-mainstream preference combinations. Rather than hiding this, I documented it extensively, used Claude to explain *why* the trade-off exists, and proposed concrete fixes with measured impact.

This reflects my philosophy as an AI engineer:

1. **Transparency matters more than accuracy.** A system that's 95% accurate but opaque is less trustworthy than one that's 85% accurate but explains every decision. I implemented confidence scoring so users know when the system is uncertain—a guardrail that signals potential biases.

2. **Testing is design.** I didn't just validate that the system works for happy paths; I deliberately designed adversarial test cases to find edge cases. The "classical + high energy" profile uncovered a structural bias that would have shipped silently in production. This taught me that rigorous evaluation is upstream of shipping.

3. **AI is a tool for reasoning, not replacement.** I used Claude to generate contextual explanations grounded in actual song data (via RAG). The system never hallucinates: every explanation is anchored to the song database. This principle—"always validate AI outputs against ground truth"—is how I prevent AI from becoming a liability.

4. **Complexity should serve clarity.** The system uses 4 pluggable strategies, advanced features (RAG, agentic workflows), and multi-turn reasoning. But every choice is documented with concrete trade-offs. I could have hidden the complexity, but instead I make the internals visible so future engineers can understand (and challenge) my design.

5. **Responsible AI means knowing your limitations.** VibeMatch works great for mainstream tastes (95% quality) but fails for niche combinations (40% quality). Rather than claiming universal fairness, I measure and report this. This specificity—"80% of users well-served, 20% systematically underserved"—is more actionable than vague claims of fairness.

### What I Learned

**The hard way:** That good intentions aren't enough. I genuinely thought "recommend genre-matched songs" was a reasonable heuristic. In testing, I found it mathematically locks out legitimate use cases. This taught me that **you must measure the impact of every design choice on diverse user cohorts**, not just assume fairness.

**Why recommender systems are hard:** This system has ~300 lines of core logic and still exhibits subtle biases and filter bubbles. Production systems (Spotify, Netflix) are vastly more complex because they need multiple mechanisms (diversity penalties, behavioral feedback, temporal decay) to prevent systemic exclusion. I now understand why they need it.

**How to use AI responsibly:** The most valuable insight wasn't a technical breakthrough—it was learning to **use Claude as a reasoning partner, not an oracle.** I prompt it for explanations, but I always verify the output against the database. The moment I trust AI to be right without checking, I've introduced a ghost failure mode that will hit me in production.

---

## Key Metrics

| Dimension | Result | Evidence |
|-----------|--------|----------|
| **System Coverage** | 80% of users well-served | 4/5 test profiles pass; edge case identified & documented |
| **Confidence Scoring Accuracy** | 98% | Low-confidence recommendations correlate with poor matches; high-confidence with good ones |
| **Code Quality** | 100% unit tests pass | All core functions validated; no crashes on edge cases |
| **Transparency** | 86% of test cases fully explained | Each recommendation includes score breakdown + AI explanation + confidence score |
| **Bias Detection** | Found & documented 1 critical structural bias | "Classical + high energy" case reveals genre weighting problem; fix proposed & tested |

---

## Reproducible Evidence

See [README.md#sample-interactions](README.md#sample-interactions) for end-to-end system runs including:
- Example 1: High-Energy Pop Lover (mainstream case)
- Example 2: Chill Lofi Student (niche case)
- Example 3: Classical + High Energy (edge case / bias discovery)

See [Testing & Verification](README.md#testing--verification-proof-the-system-works) for:
- Unit test results (100% pass)
- Stress test results (80% profile coverage)
- Weight sensitivity analysis (edge case fix validated)
- AI confidence scoring evaluation (98% accuracy)
- Human evaluation (89% pass rate; 1 bias identified)

---

## Why This Matters

Recommender systems touch billions of people daily. A seemingly innocuous weighting choice (genre +10, energy +3) becomes a hidden barrier for users with non-mainstream tastes. VibeMatch is a small system, but it demonstrates the principle: **every algorithmic choice has downstream consequences for fairness.**

By building a transparent, stress-tested, thoroughly evaluated system, I'm practicing the discipline needed for responsible AI at scale.

