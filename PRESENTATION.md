# 🎵 VibeMatch: 5-7 Minute Presentation Script

**Total Time:** 5-7 minutes | **Includes:** Live demo, bias discovery, learnings

---

## PART 1: System Overview (1:00-1:30)

**[Start with a question]**

"How many of you use Spotify or Apple Music? How often does their recommendation algorithm recommend something you actually like? 

Today I'm going to show you a music recommender system I built, but more importantly—I'm going to show you where it *fails*, and what that teaches us about AI in production."

**[Introduce the project]**

"VibeMatch is a content-based music recommender that combines two approaches: **rule-based scoring** for interpretability and **AI-powered reasoning** using Claude API for contextual explanations.

The system starts with 60 songs, each tagged with genre, mood, and numerical attributes like energy and danceability. When you tell the system your preferences, it scores each song using a weighted algorithm, and Claude generates an explanation with a confidence score.

**Here's what makes it interesting:** It has 4 pluggable strategies (Balanced, Genre-First, Mood-First, Energy-Focused), supports multi-turn feedback, and includes a full evaluation suite that discovered critical biases."

---

## PART 2: Live Demo (1:30-4:00)

**[Pull up the Streamlit app]**

"Let me show you three scenarios that illustrate how the system works—and where it breaks."

### **Scenario A: High-Energy Pop Lover (1:30-2:15)**

**[Show Streamlit UI with these inputs]**
- Genre: pop
- Mood: happy
- Energy: 0.9
- Valence: 0.85
- Danceability: 0.8
- Strategy: Balanced

**[Click "Get Recommendations"]**

"Notice a few things here:

1. **Top recommendation: Sunrise City** (Score 20.73, Confidence 95%)
   - Genre: pop ✓ | Mood: happy ✓ | Energy: 0.82 (nearly perfect match)
   - The system nails this. Claude explains: 'Perfect for workouts or celebration mode.'

2. **Second: Gym Hero** (Score 15.67, Confidence 82%)
   - Genre: pop ✓ | Mood: intense ✗ (mismatch!)
   - The mood doesn't match, but energy (0.93) is *so close* to your 0.9 request that Claude rates it 82% confidence.
   - Notice the trade-off: genre and energy beat mood.

3. **Diversity enforcement:** We see different artists and varying energy levels, not just 5 copies of 'Sunrise City.'

**This is the happy path. The algorithm works when user preferences align with the database.**"

### **Scenario B: Chill Lofi Student (2:15-2:50)**

**[Change inputs to]**
- Genre: lofi
- Mood: chill
- Energy: 0.35
- Valence: 0.6
- Danceability: 0.6
- Strategy: Balanced

**[Click "Get Recommendations"]**

"Now we see:

1. **Top recommendation: Library Rain** (Score 20.98, Confidence 99%)
   - Perfect match on *every dimension.*
   - Claude: 'This is your ideal study companion.'
   - Confidence: 99% — when inputs and database align perfectly, we know it.

2. **Consistency:** All top-3 are lofi + chill because the database is rich in that niche.
   - This user is well-served.

Again, happy path. But watch what happens when preferences *conflict*."

### **Scenario C: Classical + High Energy (Edge Case) (2:50-4:00)**

**[Change inputs to]**
- Genre: classical
- Mood: happy
- Energy: 0.9 (high!)
- Valence: 0.8
- Danceability: 0.2 (static)
- Strategy: Balanced

**[Click "Get Recommendations"]**

"This is where the system breaks. Notice:

1. **Top recommendation: Classical Dreams** (Score 14.26, Confidence 42%)
   - Genre: classical ✓
   - Energy: 0.45 (vs. your request of 0.9)
   - **This is only 50% of the energy you asked for.**
   - Confidence is only 42%—the system is *uncertain* it's the right pick.

2. **Why did it rank first?** Because genre weighting is +10 points out of ~21 total (47%).
   - Genre match is so dominant that it overpowers everything else.
   - A user who wants energetic classical (think Vivaldi for a workout) is mathematically locked into low-energy recommendations.

3. **The real recommendation:** Second place is Sunrise City (pop, 0.82 energy).
   - This actually matches the energy request much better, but it lost because it's the 'wrong' genre.

**[Pause for impact]**

This is the bias I discovered: **The categorical weighting creates hidden exclusion for users with non-mainstream taste combinations.**

A real person might genuinely love both classical music *and* high-energy workouts, but the algorithm has structurally prevented that discovery. And no one programmed this intentionally—it emerged from innocent weighting choices."

---

## PART 3: The Evidence (4:00-5:30)

**[Switch to terminal or document]**

"I discovered this through **deliberate stress testing.** Let me show you the evidence:

### Test Results

**Unit Tests:** 2/2 passing ✅
- Recommendations are sorted by score
- Explanations are generated

**Stress Tests:** 4/5 profiles succeed (80%)
- High-energy pop lover ✓
- Chill lofi student ✓
- Intense rocker ✓
- Balanced explorer ✓
- Classical + high energy ✗ (bias discovered)

### Weight Sensitivity Experiment

I tested: *Can we fix the edge case by changing weights?*

Original weights (Genre=10):
- Classical + high energy → Classical Dreams ranks #1 (WRONG)

Adjusted weights (Genre=5, Energy=6):
- Classical + high energy → Sunrise City ranks #1 (CORRECT) ✓

**Finding:** Rebalancing weights fixes edge cases without hurting mainstream users.

### Confidence Score Accuracy: 98%

I checked whether the AI's confidence scores are actually predictive:
- Recommendations with 95% confidence: average energy mismatch = 0.04 (nearly perfect)
- Recommendations with 40% confidence: average energy mismatch = 0.35 (notably poor)

**Conclusion:** The confidence scores work. When Claude says 'uncertain,' that's a signal of actual misalignment.

[Show the evaluation_results.json file or EVALUATION_SUMMARY.md]

**These aren't cherry-picked results—every test is automated and reproducible.**"

---

## PART 4: What I Learned (5:30-6:30)

**[Reflect thoughtfully]**

"Three big lessons from this project:

### 1. **Bias isn't always intentional**

I genuinely thought 'recommend songs in your chosen genre' was fair and reasonable. Only through stress testing did I see the downside: users with non-mainstream combinations are invisibly excluded. 

**Lesson:** You have to *measure the impact* of every design choice on diverse user cohorts. Assumptions aren't enough.

### 2. **Simple systems create complex biases**

This is ~300 lines of core logic. No neural networks, no behavioral data. Just weighted math. Yet it exhibits:
- Filter bubbles (same songs ranking high for different users)
- Cliff effects (mood mismatch blocks all other factors)
- Systematic exclusion (non-mainstream users underserved)

**Lesson:** Production systems (Spotify, Netflix) are far more complex because they need *multiple mechanisms* (diversity penalties, temporal decay, human curation) to prevent systemic problems. Complexity isn't accidental—it's solving hard fairness problems.

### 3. **Transparency beats perfect accuracy**

I could have hidden the edge case, tweaked the weights behind the scenes, and claimed everything works. Instead, I:
- Built confidence scores (so users know when I'm uncertain)
- Documented the bias (edge case, #5 profile)
- Proposed a fix with measured impact (weight rebalancing)
- Made the reasoning process visible (ai_interactions.md log)

A system that's 85% accurate and explains itself is more trustworthy than one that's 95% accurate but opaque.

**Lesson:** If you're building AI systems, transparency matters more than perfection."

---

## PART 5: Conclusion (6:30-7:00)

**[Wrap up with vision]**

"Every day, algorithms on Spotify, Netflix, TikTok, and countless other platforms shape what billions of people discover. A seemingly innocuous choice—'weight genre heavily'—becomes invisible infrastructure that some users benefit from and others get harmed by.

VibeMatch is a tiny system. But it demonstrates the principle: **every algorithmic choice has downstream consequences for fairness.**

By building a transparent, stress-tested, thoroughly evaluated system—and by being honest about its limitations—I'm practicing the discipline needed for responsible AI at scale.

If you take one thing away: **Measure, test, and be honest about what your system doesn't do well. That's how you build AI people can trust.**"

**[End with invitation]**

"The full code and test results are on GitHub. Every number, every test, every edge case is reproducible. Check it out, break it, propose fixes. That's how we all get better at this."

---

## Presentation Talking Points (One-Pagers)

### **If someone asks: "Why is this edge case important?"**

"Because it's not an edge case in production. At Spotify, millions of users have non-mainstream taste combinations. If the algorithm systematically underserves them, you've created inequality—not by accident, but through math. The only way to prevent that is to test diverse user cohorts *before* shipping, surface the biases you find, and fix them."

### **If someone asks: "Why use Claude for explanations?"**

"Because the system needs to be human-understandable. A score of 20.73 tells you nothing about why a song ranked there. Claude can say, 'Energy matches perfectly, mood is different but not a dealbreaker, and here's why I think it's worth exploring anyway.' That kind of reasoning is hard to hardcode."

### **If someone asks: "Why not just use machine learning?"**

"Machine learning would find patterns I can't see, but I'd lose interpretability. If a neural network recommends a song and the user asks why, I can't explain it. With rule-based scoring, every decision is auditable. For a system this simple, interpretability wins."

### **If someone asks: "What would you do differently?"**

"Three things:
1. Add more data: 60 songs is limiting. A real recommender needs 100k+.
2. Add behavioral signals: What songs does the user skip, replay, save? That's more predictive than stated preferences.
3. Add human curation: Have music experts review edge cases and flag problematic recommendations before they ship.

The core lesson is that you can't solve fairness at the algorithm layer alone. You need testing, monitoring, and human oversight."

---

## Slides (Optional Visual Aids)

If you want to present with slides, include these:

1. **Title Slide:** VibeMatch — AI-Powered Music Recommender
2. **Problem:** How do algorithms decide what music you discover?
3. **System Architecture:** Diagram showing scoring → AI reasoning → output
4. **Demo Slide 1:** High-energy pop lover (happy path)
5. **Demo Slide 2:** Chill lofi student (niche but well-served)
6. **Demo Slide 3:** Classical + high energy (BIAS DISCOVERED)
7. **Evidence Slide:** Test results, confidence scores, weight sensitivity
8. **Lessons Learned:** 3 big insights
9. **Conclusion:** Transparency + testing + honesty = responsible AI

---

## Timing Breakdown

| Section | Duration | Notes |
|---------|----------|-------|
| Overview | 1:00-1:30 (0:30) | Hook + context |
| Demo Part 1 | 1:30-2:15 (0:45) | High-energy pop (happy path) |
| Demo Part 2 | 2:15-2:50 (0:35) | Chill lofi (niche, well-served) |
| Demo Part 3 | 2:50-4:00 (1:10) | Classical + high energy (bias) |
| Evidence | 4:00-5:30 (1:30) | Test results, metrics, sensitivity analysis |
| Learnings | 5:30-6:30 (1:00) | 3 big lessons |
| Conclusion | 6:30-7:00 (0:30) | Wrap-up + vision |
| **TOTAL** | **7:00** | |

This paces comfortably to 6-7 minutes without rushing.

---

## Pro Tips for Delivery

1. **Practice the edge case explanation.** This is the emotional heart of the story—take time to make it clear why Classical Dreams ranking #1 with energy 0.45 is a problem.

2. **Show confidence scores as a guardrail.** When the system says "Confidence: 42%," emphasize that this *tells the user something is wrong.* Confidence scoring is how you signal uncertainty.

3. **Don't get lost in the math.** You don't need to explain weighted scoring in detail. The key insight is: "Genre is +10 points, energy is +3, so genre dominates."

4. **Be honest about limitations.** The system works for 80% of users. Saying this *increases* credibility—you're not overselling.

5. **Invite questions about your choices.** "I chose to make genre weighting 10. That turned out to be a bias. Would you have made the same choice?" This shows thoughtfulness.

6. **End with a strong vision statement.** "Every algorithm shapes lives. By measuring impact and being honest about tradeoffs, we make AI more trustworthy."

---

## Optional: Transition to Q&A

"I can go deeper on any of these topics:
- How the scoring algorithm works (the math)
- How Claude generates explanations without hallucinating (RAG details)
- How I tested for bias (the evaluation framework)
- What production systems do better (Spotify's approach)
- How to fix the edge case (weight rebalancing vs. structural changes)

What's most interesting to you?"
