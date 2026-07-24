# 🎤 Presentation Quick Reference

**For 5-7 minute live presentation**

---

## Before You Present

1. **Clone/Pull latest code** to verify everything works
2. **Set ANTHROPIC_API_KEY** in your terminal
3. **Have these windows open:**
   - Terminal (for running commands)
   - Browser with `localhost:8501` (for Streamlit demo)
   - This document (for timing cues)

---

## Timeline (7 minutes)

### **0:00-0:30 — Hook & Context (30s)**

**Say:**
"How many use Spotify? How often does it recommend something you actually like? Today I'm showing you a recommender system I built—but more importantly, I'm showing you where it *fails* and what that teaches us about AI in production."

**Then:** Intro the project (RAG + Claude + transparent scoring)

---

### **0:30-1:15 — Scenario A: Pop Lover (45s)**

**Demo Steps:**
1. Launch Streamlit: `streamlit run app.py`
2. Set inputs:
   - Genre: **pop**
   - Mood: **happy**
   - Energy: **0.9**
   - Valence: **0.85**
   - Danceability: **0.8**
3. Strategy: **Balanced**
4. Click "Get Recommendations"

**Say:**
"This user wants high-energy pop. See what happens?
- **#1: Sunrise City** (confidence 95%) — perfect match
- **#2: Gym Hero** (confidence 82%) — mood mismatch but energy is *so close*
- Notice the trade-off: genre and energy beat mood

This is the happy path. The algorithm works when preferences align with the database."

**Key metric to highlight:** "Confidence: 95%" — when inputs and database align, we know it.

---

### **1:15-1:50 — Scenario B: Chill Lofi (35s)**

**Demo Steps:**
1. Change inputs:
   - Genre: **lofi**
   - Mood: **chill**
   - Energy: **0.35**
   - Valence: **0.6**
   - Danceability: **0.6**
2. Click "Get Recommendations"

**Say:**
"Now a lofi student. All top-3 are lofi + chill—perfect matches. Again, happy path. But watch what happens when preferences *conflict*."

**Key metric:** "Confidence: 99%" — perfect database alignment.

---

### **1:50-3:00 — Scenario C: Classical + High Energy (BIAS!) (70s)**

**Demo Steps:**
1. Change inputs:
   - Genre: **classical**
   - Mood: **happy**
   - Energy: **0.9** (high!)
   - Valence: **0.8**
   - Danceability: **0.2**
2. Click "Get Recommendations"

**Say:**
"This is where it breaks. A user who wants energetic classical. What ranks first?

**Classical Dreams** — (confidence only 42%!)
- Genre: classical ✓
- Energy: 0.45 (vs your request of 0.9) — **only 50% of what you asked for!**

Why? Because genre is weighted +10 out of ~21 total (47%). Genre match is so dominant it locks you into your chosen genre, even if other genres would serve you better.

[Pause for impact]

**This is the bias I discovered.** A real person might love both classical *and* high-energy workouts, but the algorithm has structurally prevented that discovery. No one programmed this maliciously—it emerged from innocent weighting choices.

Look at second place: Sunrise City (pop, 0.82 energy) would actually match your energy request much better, but it lost because it's the 'wrong' genre."

**Key insight to emphasize:** "Categorical weighting creates hidden exclusion for non-mainstream taste combinations."

---

### **3:00-4:30 — Evidence & Testing (90s)**

**Switch to terminal. Show these:**

```bash
# 1. Unit tests (1-2 min)
pytest tests/test_recommender.py -v
# → "2 passed" ✅

# 2. Evaluation results (1-2 min)
python test_agent.py
# → Output shows 4/5 profiles pass, 1 bias case fails
# → Average confidence 0.76
# → Pass rate 80%

# 3. Weight sensitivity test (1-2 min)
python test_weight_sensitivity.py
# → Shows edge case FAILS with original weights
# → Shows edge case FIXED with adjusted weights
# → Proves rebalancing works without breaking mainstream users
```

**Say while showing:**
"Here's the evidence:

**Unit Tests:** 2/2 passing. Core functions work.

**Stress Tests:** I deliberately tested 5 diverse user profiles:
- High-energy pop lover ✓
- Chill lofi student ✓
- Intense rocker ✓
- Balanced explorer ✓
- Classical + high energy ✗ (edge case bias)

**Pass rate: 80%** (4 of 5 profiles well-served)

**Average Confidence: 0.76** — the system is calibrated. When confidence drops below 50%, it signals a real problem (like the classical case).

**Weight Sensitivity:** I tested if we can fix the edge case by adjusting weights. Original weights (Genre=10, Energy=3): classical case fails. Adjusted weights (Genre=5, Energy=6): classical case is fixed. And mainstream users are unaffected!

**Finding:** Rebalancing works, suggesting the categorical-matching approach itself is the constraint, not the weights."

---

### **4:30-6:00 — What I Learned (90s)**

**Say (from heart):**

"Three big lessons:

**1. Bias isn't always intentional.** I genuinely thought 'recommend songs in your chosen genre' was fair. Only through stress testing did I see the downside: users with non-mainstream combinations are invisibly excluded. 

**Lesson:** You have to *measure the impact* of every design choice on diverse user cohorts.

**2. Simple systems create complex biases.** This is ~300 lines of code. Just weighted math. No neural networks, no behavioral data. Yet it exhibits filter bubbles, cliff effects, systematic exclusion.

Production systems (Spotify, Netflix) are far more complex because they need *multiple mechanisms* (diversity penalties, temporal decay, human curation) to prevent systemic problems. Complexity isn't accidental—it's solving hard fairness problems.

**3. Transparency beats perfect accuracy.** I could have hidden the edge case and claimed everything works. Instead:
- I built confidence scores (so users know when I'm uncertain)
- I documented the bias (edge case profile)
- I proposed a fix with measured impact (weight rebalancing)
- I made the reasoning visible (logs, traces)

A system that's 85% accurate and explains itself is more trustworthy than one that's 95% accurate but opaque."

---

### **6:00-6:30 — Conclusion & Vision (30s)**

**Say:**

"Every day, algorithms on Spotify, Netflix, TikTok shape what billions discover. A seemingly innocuous choice—'weight genre heavily'—becomes invisible infrastructure that some users benefit from and others get harmed by.

VibeMatch is tiny. But it demonstrates the principle: **every algorithmic choice has downstream consequences for fairness.**

By building a transparent, stress-tested, thoroughly evaluated system—and by being honest about its limitations—I'm practicing the discipline needed for responsible AI at scale.

If you take one thing away: **Measure, test, and be honest about what your system doesn't do well. That's how you build AI people can trust.**

The full code, tests, and metrics are on GitHub. Everything is reproducible. Check it out, break it, propose fixes."

---

## Key Numbers to Remember

| Metric | Number | Context |
|--------|--------|---------|
| Songs in database | 60 | Small but diverse catalog |
| Profiles tested | 5 | Stress test coverage |
| Pass rate | 80% (4/5) | Mainstream users well-served |
| Average confidence | 0.76 | Calibrated to actual quality |
| Bias case confidence | 42% | System signals when uncertain |
| Unit test pass rate | 100% (2/2) | Core functions reliable |
| Edge case energy mismatch (original) | 50% | Classical case shows the problem |
| Edge case energy mismatch (fixed) | 2% | Rebalancing proves solution |

---

## If You Get Stuck During Demo

**If Streamlit won't launch:**
- Show this screenshot from README instead
- Or run: `python src/main.py` (CLI version, same output)

**If you forgot the classical case inputs:**
- Genre: classical, Mood: happy, Energy: 0.9 (the high one!), others default

**If someone asks why 60 songs:**
- "Real recommenders have millions. 60 is enough to demonstrate principles and find edge cases. With more data, the niche bias would be more pronounced."

**If someone asks why not use ML:**
- "Machine learning would find patterns I can't see, but I'd lose interpretability. If a neural network recommends a song and the user asks why, I can't explain it. With rule-based scoring, every decision is auditable. For a system this simple, interpretability wins."

**If someone asks about the fix:**
- "Weight rebalancing (Genre 5, Energy 6) fixes edge cases. But the real solution in production would be behavioral data ('What did you actually listen to?') + diversity mechanisms + human review."

---

## Talking Points (If Asked)

**"Why is this edge case important?"**
→ At Spotify, millions have non-mainstream taste combos. If the algorithm systematically underserves them, you've created inequality through math.

**"Why use Claude for explanations?"**
→ A score of 20.73 means nothing. Claude can explain trade-offs: "Energy matches perfectly, mood is different, but here's why I think it's worth exploring anyway."

**"How did you discover the bias?"**
→ I deliberately designed stress tests for diverse user profiles. The classical + high energy case exposed the genre dominance problem.

**"What would you do differently?"**
→ Add behavioral signals (skips, replays, saves), more data (100k+ songs), human curation, and A/B test changes before shipping.

---

## After Your Presentation

- Offer to answer questions
- Mention PORTFOLIO.md for the reflection
- Mention GitHub repo for code walkthrough
- (Optional) Mention Loom video link if you recorded one

**Good luck! You've got this. 🎵**
