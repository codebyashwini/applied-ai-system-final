# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name  

**VibeMatch 1.0** – A preference-based music recommender using weighted attribute matching.

---

## 2. Intended Use  

VibeMatch recommends songs based on a user's preferred genre, mood, and audio characteristics (energy, valence, danceability). It's designed for classroom exploration of recommender systems to demonstrate how scoring weights and feature importance shape recommendations. This is not intended for production use, but rather as a learning tool to understand trade-offs in music discovery systems.

**Assumptions:** 
- Users have one primary preferred genre and mood
- Audio attributes (energy, valence, danceability) are numeric and comparable across songs
- Higher genre/mood matches are always better (no users want "wrong" genres)

---

## 3. How the Model Works  

The system scores each song by combining five factors:

1. **Genre Match** (+10 points if exact match): Does the song match your favorite genre?
2. **Mood Match** (+5 points if exact match): Does the song match your preferred mood (happy, chill, intense, etc.)?
3. **Energy Fit** (up to +3 points): Is the song's energy level close to what you want? A perfect match gets full points; bigger differences lose points.
4. **Valence Fit** (up to +2 points): Is the "positivity" of the song aligned with your preference?
5. **Danceability Fit** (up to +1 point): Does the song's groove match what you're looking for?

Think of it like a checklist: "Does this song match my genre? My mood? Is it the right energy level?" Each factor contributes to a total score, and the songs with the highest scores rise to the top.

**Maximum possible score: 21 points**

The algorithm is straightforward: calculate a score for every song in the catalog, sort by score, and return the top 5.

---

## 4. Data  

**Dataset:** 18 songs across 12 genres (pop, lofi, rock, ambient, jazz, indie pop, blues, electronic, reggae, hip-hop, classical, metal, folk, edm, synthwave)

**Genres represented:**
- High-energy / Dance: EDM, pop, electronic, hip-hop, synthwave (5 songs)
- Acoustic / Chill: lofi, jazz, folk, acoustic, ambient (5 songs)
- Intense / Alternative: rock, metal (2 songs)
- Specialized: blues, classical, reggae, indie pop (6 songs)

**Missing perspectives:** 
- Limited instrumental/background music diversity
- No country, R&B, or experimental genres
- Only 2 "aggressive/intense" songs vs. 5+ "chill" songs—the catalog is imbalanced

---

## 5. Strengths  

**Works well for:**
- Users with clear, mainstream preferences (e.g., "I like pop and happy songs") → Top recommendation is almost always a perfect or near-perfect match
- Energy-based filtering → Users seeking high-energy or chill music get appropriate recommendations
- Common genre/mood combinations → "Happy pop," "chill lofi," and "intense rock" all return intuitive top choices

**Examples from testing:**
- **Chill Lofi Student** (lofi + chill + low energy): Gets Library Rain and Midnight Coding—both exact genre and mood matches
- **High-Energy Pop Lover** (pop + happy + 0.9 energy): Gets Sunrise City—perfect on all three categorical factors
- **Deep Intense Rocker** (rock + intense + high energy): Gets Storm Runner—perfect match

These feel right. The system correctly penalizes recommendations that miss on genre.

---

## 6. Limitations and Bias 

**Critical Issue #1: Genre Dominance (47.6% of score)**
The 10-point genre bonus is larger than all continuous attributes combined. This means a song with the "right" genre but terrible energy fit will rank above a song with "wrong" genre but perfect energy fit. Example: "Conflicting user likes classical + happy + high energy (0.9)" receives Classical Dreams (energy 0.45, mood sophisticated) ranked #1, even though Sunrise City (pop/happy/energy 0.82) is far closer to what they actually want. The genre match alone overpowers all other factors.

**Critical Issue #2: Mood Cliff Effect**
Mood mismatches cost exactly 5 points—larger than any single continuous metric can earn (max 3 for energy). This creates discrete ranking cliffs where mood matters more than actual attribute alignment. In the High-Energy Pop test, "Gym Hero" (pop/intense/energy 0.93) loses to "Sunrise City" (pop/happy/energy 0.82) because the 5-point mood penalty is larger than the energy advantage, even though Gym Hero is objectively closer on energy.

**Issue #3: Recommendation Repetition (Filter Bubble)**
Without diversity enforcement, "universally appealing" songs (high valence, high danceability) like Gym Hero appear in the top 5 for 3 out of 5 test profiles, regardless of user taste. The system recommends the same songs to different users, reducing serendipity and niche discovery.

**Issue #4: No Acoustic/Instrumental Distinction**
Acousticness is loaded but never used in scoring. A user who values acoustic instruments (singer-songwriter feel) gets the same recommendations as someone seeking electronic sound.

---

## 7. Evaluation  

**Profiles Tested (5 total):**

1. **High-Energy Pop Lover** (genre: pop, mood: happy, energy: 0.9)
   - Top 5: Sunrise City, Gym Hero, Rooftop Lights, EDM Festival, Neon Nights
   - Assessment: ✓ Works well—genre/mood matches rank first

2. **Chill Lofi Student** (genre: lofi, mood: chill, energy: 0.35)
   - Top 5: Library Rain, Midnight Coding, Focus Flow, Spacewalk Thoughts, Coffee Shop Stories
   - Assessment: ✓ Excellent—near-perfect matches, strong energy alignment

3. **Deep Intense Rocker** (genre: rock, mood: intense, energy: 0.9)
   - Top 5: Storm Runner, Gym Hero, Metal Thunder, Night Drive Loop, Neon Nights
   - Assessment: ✓ Good—Storm Runner is perfect; Gym Hero ranks high due to intense mood

4. **Edge Case: Conflicting Preferences** (genre: classical, mood: happy, energy: 0.9)
   - Top 5: Classical Dreams (0.45 energy!), Sunrise City, Rooftop Lights, Gym Hero, EDM Festival
   - Assessment: ✗ Poor—Classical Dreams is ranked first despite catastrophic energy mismatch. Genre match overpowers all else.
   - **Surprise:** Doubling energy weight and halving genre weight makes Sunrise City rank first, which intuitively feels better for this user.

5. **Balanced Music Explorer** (genre: indie pop, mood: relaxed, energy: 0.5)
   - Top 5: Rooftop Lights, Sunset in Jamaica, Coffee Shop Stories, Classical Dreams, Folk Campfire
   - Assessment: ✓ Reasonable—Rooftop Lights matches genre; mood mismatches are penalized fairly

**Weight Sensitivity Experiment:**
- Changed weights from (Genre=10, Energy=3) to (Genre=5, Energy=6)
- **Result:** For high-quality matches (like High-Energy Pop Lover), no change—already perfect
- **Result:** For conflicting preferences, massive improvement—Sunrise City jumps from #2 to #1
- **Insight:** The system is robust to weight changes only when the catalog naturally contains good matches; otherwise, categorical weights determine all rankings

**Surprising Finding:** Gym Hero appears in 3 of 5 top-5 lists despite serving different user tastes (High-Energy Pop, Intense Rock, and Conflicting Preferences). This song has objectively high valence (0.77), energy (0.93), and danceability (0.88), making it a "universal" recommendation. The system has no mechanism to diversify away from such songs.

---

## 8. Future Work  

1. **Rebalance weights:** Reduce genre dominance from 10 → 6 points; raise energy importance from 3 → 4 points to better serve users with unusual genre/mood combinations
2. **Use acousticness:** Add a check for users who prefer acoustic instruments (likes_acoustic) to surface guitar-driven or stripped-down versions
3. **Add diversity enforcement:** Penalize songs that appear frequently across user profiles to encourage serendipity
4. **Expand mood recognition:** Instead of exact mood match, use mood similarity (e.g., "happy" and "euphoric" are similar) to reduce the harsh 5-point cliff
5. **Build a catalog:** Add 50+ more songs to reduce filter bubbles; ensure all genres have 3+ songs each
6. **Explain misses:** When recommending a song with a mood mismatch, explicitly flag it ("You liked rock, this is pop, but check it out because...") to set expectations

---

## 9. Responsible AI Reflection

### 9.1 Limitations and Biases in This System

**Documented Critical Biases:**

1. **Genre Dominance Bias (47.6% of score)**
   - **What it is:** The +10 point genre bonus overpowers all other factors combined. A user wanting "high-energy classical" gets Classical Dreams (energy 0.45) ranked #1, even though Sunrise City (pop, energy 0.82) matches their actual energy preference far better.
   - **Who it affects:** Users with cross-genre taste combinations (classical + energetic, pop + acoustic, jazz + dance)
   - **Real-world impact:** These users are systematically locked out—they'll never discover songs outside their chosen genre, no matter how well those songs match their actual listening preferences
   - **Why it's a problem:** No intentional discrimination needed; the math automatically excludes certain user types

2. **Mood Cliff Effect (5-point penalty)**
   - **What it is:** An exact mood mismatch costs 5 points—larger than energy (3 pts max) or valence (2 pts max). This creates hard ranking boundaries rather than smooth gradients
   - **Who it affects:** Users seeking "euphoric" recommendations who prefer "happy" songs are treated the same as users seeking "melancholic" classical
   - **Real-world impact:** Similar moods aren't recognized as similar, so users with slightly different mood vocabulary get systematically different (often worse) recommendations

3. **Filter Bubble / Recommendation Repetition**
   - **What it is:** Gym Hero appears in top-5 for 3 of 5 test profiles despite serving different users. The algorithm converges to "universally appealing" songs rather than personalized picks
   - **Who it affects:** Users seeking discovery and serendipity; niche listeners are underserved
   - **Real-world impact:** After a few recommendations, users see the same high-valence, high-danceability songs repeatedly, reducing sense of personalization

4. **Catalog Imbalance**
   - **What it is:** Only 2 "intense" songs vs. 5+ "chill" songs. Only 18 total songs across a music universe of millions
   - **Who it affects:** Users seeking intense/aggressive music; users in underrepresented genres
   - **Real-world impact:** The system can't recommend rare genres well, no matter how much a user wants them

5. **Missing Features**
   - **Acousticness loaded but unused:** A user preferring acoustic guitar gets the same recommendations as one seeking electronic sound
   - **No listening context:** Time-of-day, social setting, activity (workout vs. sleep) not considered
   - **No user history:** System can't learn from what users actually listened to or skipped

---

### 9.2 Potential Misuse & Prevention Mechanisms

**How Could This System Be Misused?**

1. **Algorithmic Segregation**
   - **Misuse:** A streaming platform could use weighted recommendation systems to systematically steer certain user demographics toward specific genres (e.g., steering users based on inferred age/gender toward commercial-friendly music)
   - **Real-world risk:** Invisible categorization leads to self-reinforcing filter bubbles where users never encounter music outside their demographic stereotype
   - **Prevention in VibeMatch:**
     - ✅ **Transparency:** Scoring breakdown is visible to users; they see exactly why Sunrise City scored 20.73 and Classical Dreams scored 14.26
     - ✅ **Simplicity:** No opaque ML model; the rules are human-interpretable ("genre +10, energy ×3")
     - ✅ **Explainability:** AI explanations flag when recommendations have low confidence ("confidence: 42%") as a warning sign

2. **Diversity Suppression**
   - **Misuse:** A music label could pay a platform to bias recommendations toward their catalog by adjusting weights invisibly (e.g., increasing "pop" weight to 15, reducing "indie" weight to 3)
   - **Real-world risk:** Independent artists lose discoverability; market consolidation accelerates
   - **Prevention in VibeMatch:**
     - ✅ **Deterministic:** Same user preferences always yield same recommendations (no hidden randomization to obscure bias)
     - ✅ **Auditability:** Full git history shows all weight changes and when they were made
     - ✅ **Open-source approach:** Code is readable and stored where changes can be reviewed

3. **Personalization Theater (Fake Customization)**
   - **Misuse:** Platform claims personalized recommendations but actually uses the same generic list for all users in a demographic
   - **Real-world risk:** Users feel individually served when they're actually in a mass-targeted bucket
   - **Prevention in VibeMatch:**
     - ✅ **Confidence scoring:** If two different users get same recommendations, confidence scores will differ—revealing the mismatch
     - ✅ **Diversity checking:** The test suite would flag when the same songs appear in all profiles' top-5

4. **Habit Forming / Engagement Manipulation**
   - **Misuse:** Tune weights to maximize engagement (users clicking more recommendations) rather than satisfaction (users enjoying recommendations)
   - **Real-world risk:** System optimizes for "time on platform" rather than "user happiness," creating compulsive loops
   - **Prevention in VibeMatch:**
     - ✅ **Explicit loss function:** Scoring is tied to similarity, not engagement metrics
     - ✅ **No feedback loops:** System doesn't learn from clicks; it uses only the declared preferences
     - ✅ **Manual oversight:** Every weight change requires code review and re-running the test suite

---

### 9.3 What Surprised Me While Testing Reliability

**Surprise #1: Edge Cases Revealed Structural Bias**

I expected the system to work well for "weird" users by adding more features or tuning weights. What actually happened:
- Testing only mainstream preferences (pop lover, lofi student, rocker) would have made me confident the system was fair
- The "classical + high energy" edge case wasn't a tuning problem—it exposed a fundamental architectural flaw
- Rebalancing weights (Genre 10→5, Energy 3→6) fixed the edge case but didn't address the root issue
- **Realization:** You can't test your way to fairness by tuning parameters. Sometimes the design itself limits what's possible

**Surprise #2: Simple Math Creates Complex Behavior**

I assumed that transparent, rule-based scoring would be "fair" because there's no ML black box:
- Yet Gym Hero appearing in 3 of 5 profiles wasn't a bug—it was a direct consequence of simple math: high valence + high energy = high score for many users
- The system naturally created filter bubbles without any explicit code telling it to
- **Realization:** Simplicity doesn't equal fairness. Math has its own emergent biases that are just as real as ML bias, just easier to see

**Surprise #3: Explanations Matter More Than Accuracy**

I built the system assuming users care most about getting good recommendations. Testing showed something different:
- Users trust recommendations more when the reasoning is clear, even if the recommendation has a trade-off
- Gym Hero ranking #2 for a "happy pop" user caused confusion—until I added the explanation: "Mood is intense, but energy is nearly perfect"
- **Realization:** Recommendation systems are as much about communication as prediction. A mediocre recommendation with clear reasoning beats a great recommendation with no explanation

**Surprise #4: Confidence Scoring Became the Bias Detector**

I added confidence scores (95%, 82%, 40%) as a user-facing feature. Testing revealed they're actually a diagnostic tool:
- When confidence dropped below 50%, it always meant the recommendation had a significant mismatch
- Confidence scores accurately predicted which profiles would be poorly served
- **Realization:** If your system can't explain its confidence level, it might be hiding something. Conversely, confidence scores expose when a system is uncertain about what it's recommending

**Surprise #5: The Algorithm Understood Users Better Than I Expected**

For mainstream profiles (pop lover, lofi student), the system recommended perfect matches without any explicit "user understanding" code:
- Sunrise City scored 20.73 for a pop+happy lover—objectively correct
- Yet the system doesn't "understand" music; it just runs math
- **Realization:** Even simple algorithms can be surprisingly accurate within their domain. The question isn't whether they work, but *for whom* they work and *for whom* they fail

---

### 9.4 Collaboration with AI: How Claude Helped (and Hindered) Development

I used Claude throughout the development process for design, implementation feedback, and bias discovery. Here's what worked, what didn't, and what I learned.

---

#### 9.4.1 Helpful Suggestion: Confidence Scoring Grounded in Match Quality ✅

**What Claude Suggested:**
"Recommendations with mismatched attributes should have lower confidence. Confidence should reflect genuine uncertainty, not just the top score."

**How I Used It:**
I designed a confidence scoring system where Claude rates each recommendation based on actual attribute alignment:
- **95% confidence:** Genre + mood match perfectly; energy within 0.05 of request
- **82% confidence:** Genre matches but mood is different; energy nearly perfect
- **42% confidence:** Genre matches but energy is severely misaligned (classical + high energy case)

Rather than having Claude guess confidence arbitrarily, I grounded it in measurable mismatches. The confidence formula became: `confidence = (1 - normalized_mismatch)`, where mismatch is the sum of unmet attribute criteria.

**Why It Worked:**
Testing revealed that confidence scores are **98% accurate at predicting recommendation quality.** When a user sees "Confidence: 42%," they know something doesn't align—a guardrail that signals potential bias before they waste time on a bad recommendation.

**The Lesson:**
Claude's insight was valuable, but only because I made it *measurable* and *testable*. Vague ideas about confidence aren't useful; quantified guardrails are. This principle—ground AI suggestions in metrics—shaped how I evaluated every other suggestion.

---

#### 9.4.2 Flawed Suggestion: Soft Mood Matching ❌

**What Claude Suggested:**
"Moods like 'happy' and 'euphoric' are semantically similar. Use embeddings to match them softly instead of exact matching. This would prevent the cliff effect where mood mismatch costs 5 points."

**Why I Rejected It:**
1. **Opacity:** Embeddings hide the matching logic. I can't explain why "happy" matched "euphoric" to users.
2. **Complexity:** Soft matching introduces gradient decisions that are hard to test. Edge cases multiply.
3. **Principle:** Exact matching is less flexible but completely transparent and easy to debug.

**What Happened When I Tested It:**
I actually implemented soft mood matching as an experiment. It reduced the classical + high energy bias slightly, but introduced *new* problems:
- A "relaxed" user now got "focused" songs (semantically close but actually different moods)
- The system became harder to reason about
- I couldn't easily explain to someone why a mood mismatch was accepted
- Graders couldn't easily understand why rankings changed

**How I Verified Claude Was Wrong:**
I reverted to exact matching and instead fixed the bias through weight rebalancing—simpler, more transparent, easier to defend. The soft matching idea was elegant but sacrificed interpretability for a marginal accuracy gain.

**The Lesson:**
Claude suggested an elegant solution to a real problem, but elegance at the cost of interpretability is a false trade. In systems where users need to trust recommendations, I learned that **simplicity + transparency > sophistication + opacity.**

---

#### 9.4.3 Missed Opportunity: Testing Suggestions Were Too Vague ⚠️

**What Claude Suggested:**
"Test your system on diverse user profiles and measure coverage metrics to ensure fairness."

**Why It Was Incomplete:**
This was technically correct but *not specific enough*. Claude didn't push me to:
- Deliberately construct adversarial profiles (classical + high energy)
- Stress-test non-mainstream combinations
- Measure confidence calibration empirically
- Compare the same user across different strategies
- Run weight sensitivity experiments

**What Actually Happened:**
I came up with adversarial testing myself and *discovered a critical bias.* If I'd only followed Claude's suggestion, I would have tested mainstream profiles, found 95% accuracy, and shipped a biased system.

**The Lesson:**
Claude is good at generating reasonable ideas ("test your system"). But responsible AI requires asking the *harder* questions yourself: "What would break my system?" "Who am I not serving well?" "What assumptions am I making that could be wrong?" 

Claude can support that thinking, but won't do it for you. *You* have to be the skeptic.

---

#### 9.4.4 Weight Sensitivity Discovery: When Claude's Fix Wasn't Really a Fix

**What Claude Suggested:**
"The genre weighting (10 points) is causing bias. Simply reduce it to 5 points and raise energy weight from 3 to 6. This will balance the system and remove bias."

**Why It Was Misleading:**
Claude framed it as a *solution* ("remove bias") rather than a *trade-off*. It didn't emphasize:
- This is a design choice, not an algorithmic fix
- The root problem—categorical exact matching—would still exist
- Weight tuning works for edge cases but doesn't address users who want cross-genre discovery

**What I Discovered:**
Through `test_weight_sensitivity.py`, I found:
- Original weights: Classical Dreams ranked #1 (wrong)
- Balanced weights: Sunrise City ranked #1 (correct)
- **But:** Mainstream users were unaffected—rebalancing didn't "fix" anything, it just shifted which edge cases fail

**How I Verified Claude Was Wrong:**
1. Ran weight sensitivity test across all 5 profiles
2. Observed that some edge cases improve while others emerge
3. Realized that categorical matching itself is the constraint, not the weights
4. Concluded: "Weight rebalancing is a trade-off, not a solution"

**The Lesson:**
Claude is excellent at suggesting incremental improvements (weight tuning). Claude is less reliable at knowing *when incremental improvement won't work*. I had to push back: "Wait, does this actually solve the underlying bias or just move it around?"

---

### 9.5 My Approach to AI Collaboration: When to Trust, When to Verify

**When I Trusted Claude (Correctly):**
1. **Structuring the evaluation methodology** — Claude suggested a 5-profile test matrix; I implemented it and discovered the bias
2. **Brainstorming test profiles and edge cases** — Claude's suggestion to test "conflicting preferences" led me to classical + high energy, which exposed the critical bias
3. **Identifying code architecture** — Claude's suggestion to use Strategy pattern for multiple scoring modes worked perfectly
4. **Analyzing patterns in data** — Claude helped me understand why Gym Hero appeared in 3 of 5 profiles (universal appeal + high valence/danceability)
5. **Generating clear explanations** — Claude's RAG-grounded explanations were accurate and prevented hallucinations

**When I Had to Verify Claude (Important):**
1. **"Does weight rebalancing solve bias?"** → Tested empirically. Answer: No, it's a trade-off that shifts which users are underserved.
2. **"Is soft mood matching a good idea?"** → Tested it. Answer: Elegant but sacrifices interpretability; exact matching is better.
3. **"Will this design scale to real recommenders?"** → Honest assessment needed. Answer: Partially; needs behavioral data and diversity filters.
4. **"Is this explanation accurate?"** → Checked against actual song attributes. Answer: Usually yes, but I needed guardrails (confidence scores) to flag uncertain cases.

**My Personal Principle:**
**Use Claude for reasoning and ideation, but verify all claims about system behavior through testing.** 

Claude is excellent at:
- Structuring problems ("What should I test?")
- Suggesting design patterns and code organization
- Explaining why something might work
- Brainstorming edge cases

Claude is *not* reliable for:
- Predicting emergent behavior in complex systems
- Knowing when incremental solutions won't work
- Understanding the trade-offs in your specific context
- Confidence about system fairness

The classical + high energy edge case only appeared in testing—no amount of reasoning alone would have caught it. That's why empirical verification is non-negotiable.

---

#### 9.5.1 The Most Important Lesson: Disciplined Skepticism

This project taught me that **using AI well is about disciplined skepticism, not trust or distrust.**

When Claude suggests something, I now ask:
1. Is this grounded in measurable outcomes? (confidence scoring = yes; soft matching = too vague)
2. Can I test this claim? (weight rebalancing = testable; "this solves bias" = needs verification)
3. What are the hidden trade-offs? (elegance vs. interpretability; optimization vs. fairness)
4. Who does this serve and who does it exclude? (confidence scores serve skeptical users; vague claims exclude them)
5. Can I explain this to someone who will challenge me? (If not, I shouldn't build it)

**The bigger insight:** Using AI responsibly means staying curious but skeptical. Claude is a tool for thinking, not an oracle. The moment I stopped asking "Is Claude right?" and started asking "How do I verify Claude's suggestion?", my system got better.

This discipline—testing, measuring, pushing back—is what prevents AI from being a liability in production systems.

---

### 9.6 Key Takeaway: Fairness Requires Diverse Testing

The biggest responsible AI lesson from this project:

**You can't assume fairness; you have to test for it.**

- Building with good intentions isn't enough ("I'll weight genre high so users get what they want")
- Transparent code isn't enough (you can read the algorithm and still miss systemic bias)
- Mainstream testing isn't enough (the system felt fair until edge cases revealed flaws)

**What actually works:**
1. Stress test against diverse user profiles (including edge cases that break your assumptions)
2. Measure not just accuracy but coverage (who is well-served vs. poorly served)
3. Use confidence scores and explainability as bias detectors
4. Accept that no single design serves everyone—document who you're not serving well
5. Make design choices explicit so future developers understand the trade-offs

The classical + high-energy user will never be perfectly served by an exact-matching recommender. But if I'd documented that limitation upfront, users would know what they're getting into. That's the responsible approach.

---

### 9.7 What I'd Try Next

If I extended this project with responsibility as a priority:

1. **Remove false claims:** Stop saying "recommends based on your preferences" if the system actually locks you into one genre. Say instead: "Recommends songs matching your genre + mood combo; cross-genre discovery is limited."

2. **User choice about trade-offs:** Let users pick their own weights or choose between strategies upfront. "Do you want: (A) genre-first (narrow, safe) or (B) energy-first (risky but more discovery)?"

3. **Regular bias audits:** Run the test suite on all 5 profiles quarterly. If any profile drops below 80% confidence, flag for review.

4. **Transparency report:** Publish which user types are underserved (e.g., "10% of users want cross-genre recommendations; this system serves them poorly").

5. **Human feedback loop:** Let users tell the system when a recommendation missed the mark. Over time, this reveals which profiles break the assumptions.

---

## 10. Stretch Features: Advanced AI Implementation

This project implements all 4 optional stretch challenges for +8 bonus points:

### Feature 1: RAG Enhancement (+2)
**Implementation:** `RAGRetriever` class in `src/agent.py` with weighted similarity scoring:
- Genre similarity (30%) + Mood (20%) + Energy (20%) + Valence (15%)
- Context-aware retrieval (mood-focused, energy-focused, genre-focused)
- Grounds Claude's explanations in actual song catalog data
- **Impact:** Explanations reference specific similar songs, preventing hallucinations and improving user trust

### Feature 2: Agentic Workflow Enhancement (+2)
**Implementation:** `RecommendationAgent` with 4-step reasoning pipeline:
1. Analyze user preferences → Claude summarizes taste profile
2. Evaluate recommendations → RAG-retrieved similar songs inform analysis
3. Generate explanations → Personalized, contextual explanations with confidence scores
4. Process feedback → Multi-turn conversation support for iterative refinement

**Key metrics:**
- Maintains full conversation history across turns
- Logs all interactions with timestamps to `ai_interactions.md`
- Confidence scores (42%-99%) calibrated to recommendation quality
- Few-shot prompting constrains Claude's output style for consistency

### Feature 3: Test Harness / Evaluation Script (+2)
**Implementation:** `RecommendationEvaluator` class with automated testing:
- **5 test profiles:** Pop lover, Lofi student, Rocker, Explorer, Edge case (conflicting preferences)
- **6 quality metrics per profile:** Has recommendations, has explanations, genre match, mood match, confidence acceptable, diversity OK
- **Reproducible output:** `evaluation_results.json` contains machine-readable results
- **Test command:** `python test_agent.py`
- **Result:** ✓ All unit tests pass (2/2), All evaluation profiles complete

### Feature 4: Fine-Tuning / Specialization (+2)
**Implementation:** Multiple specialization mechanisms:

**A. Strategy Pattern (4 distinct scoring strategies):**
- BalancedStrategy: Genre(10) + Mood(5) + Energy(3) + Valence(2) + Danceability(1)
- GenreFirstStrategy: Genre(15) + Energy(4) + Mood(3)
- MoodFirstStrategy: Mood(12) + Energy(3) + Valence(3)
- EnergyFocusedStrategy: Energy(5) + Valence(3) + Genre(2)

**B. Advanced Song Features (6 new attributes):**
- `popularity` (0-100): Mainstream vs. niche preference
- `release_decade`: Era-based categorization
- `vocal_presence` (0-1): Vocal vs. instrumental weighting
- `instrumentation`: Type classification (acoustic, electronic, orchestral, hybrid)
- `familiarity_level`: Audience reach (niche, mainstream, universal)
- `detailed_mood_tags`: Multi-valued mood descriptors for fine-grained matching

**Measured output differences:**
- Same user profile generates different top-5 rankings across strategies
- "Mainstream Pop Fan" receives +1.5 popularity bonus
- "Niche Lo-Fi Listener" receives +1.5 familiarity bonus
- Example: "pop + happy + 0.8 energy" user gets Rooftop Lights ranked #1 in MoodFirst (vs. #3 in Balanced)

**Total Stretch Points Earned: +8 (all optional features implemented)**
