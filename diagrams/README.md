# System Architecture Diagrams

This directory contains system architecture diagrams for the Music Recommender System project.

## Contents

### `architecture.mmd`
**Music Recommender System Architecture Diagram**

A comprehensive Mermaid diagram showing:
- **Input Layer**: User preferences and recommendation settings
- **Core Engine**: Song database and recommendation logic
- **Scoring Strategies**: 4 different strategy implementations (Balanced, Genre-First, Mood-First, Energy-Focused)
- **Processing Pipeline**: Scoring → Diversity filtering → Ranking
- **AI Analysis**: RAG retriever and Claude agent with multi-step reasoning
- **Testing & Evaluation**: Automated test harness with predefined user profiles
- **Human Review**: Manual evaluation and feedback loops
- **Logging**: Audit trails and interaction logs

## Viewing the Diagram

### Option 1: Mermaid Live Editor
Copy the contents of `architecture.mmd` to [Mermaid Live Editor](https://mermaid.live) to view and edit.

### Option 2: GitHub
The diagram will render automatically in GitHub's web interface when viewing the `.mmd` file.

### Option 3: IDE with Mermaid Support
Use any IDE with Mermaid preview support (VS Code with Mermaid extension, etc.)

## Architecture Layers

### 1. Input Layer
- **User Preferences**: Genre, mood, energy level, valence, danceability
- **Recommendation Settings**: Choice of strategy, k (number of recommendations), diversity mode

### 2. Core Recommendation Engine
- **Data Loader**: Loads 60+ songs from CSV with 6+ attributes
- **Song Database**: In-memory storage with comprehensive metadata (genre, mood, energy, valence, danceability, popularity, etc.)

### 3. Scoring Strategies (Strategy Design Pattern)
Each strategy provides a different approach to scoring:
- **Balanced Strategy**: Genre (10) + Mood (5) + Energy (3) + Valence (2) + Danceability (1)
- **Genre-First Strategy**: Genre (15, PRIORITY) + Energy (4) + Mood (3) + Valence (1.5)
- **Mood-First Strategy**: Mood (12, PRIORITY) + Genre (6) + Energy (3) + Valence (1)
- **Energy-Focused Strategy**: Energy (5, PRIORITY) + Valence (3) + Genre (3) + Mood (2)

### 4. Recommendation Processing
- **Scoring Engine**: Applies selected strategy to compute match scores
- **Diversity Filter**: Penalty-based constraints to prevent "filter bubble" effect
- **Ranking Engine**: Sorts by score and returns top-k results

### 5. AI-Powered Analysis (Optional)
Enabled when `ANTHROPIC_API_KEY` is set:
- **RAG Retriever**: Finds contextually relevant songs using similarity metrics
- **Claude Agent**: Multi-turn conversation for refined explanations
  - Step 1: Analyze user taste profile
  - Step 2: Present recommendations with context
  - Step 3: Generate refined natural-language explanations
- **Conversation History**: Maintains multi-turn context for coherent explanations
- **Reasoning Trace**: Logs each step for transparency

### 6. Output & Presentation
- **Explanation Generator**: Parses Claude's output into structured format
- **Recommendation Output**: Ranked songs with scores, explanations, and confidence levels

### 7. Testing & Evaluation
- **Test Profiles**: 6 predefined user personas (e.g., "Upbeat Pop Lover", "Classical Purist")
- **RecommendationEvaluator**: Automated test harness running recommender + agent
- **Quality Checks**: Validates genre match, mood match, diversity constraints
- **Metrics**: Computes pass rate, average confidence, quality scores

### 8. Human Review & Iteration
- **Manual Evaluation**: Humans inspect results for relevance and diversity
- **Feedback Processing**: User feedback drives iterative preference adjustment via agent

### 9. Persistent Logging
- **ai_interactions.md**: Complete log of all agentic workflow interactions
- **EVALUATION_SUMMARY.md**: Test results and performance metrics

## Key Features Demonstrated

| Feature | Component | Purpose |
|---------|-----------|---------|
| **4 Scoring Strategies** | Strategy Pattern | Different recommendation philosophies |
| **Diversity Filtering** | Diversity Filter | Prevent echo chambers |
| **Retrieval-Augmented Generation** | RAG Retriever | Context-aware similarity |
| **Agentic Workflow** | Claude Agent | Multi-step reasoning |
| **Multi-turn Dialog** | Conversation History | Coherent interactions |
| **Automated Testing** | RecommendationEvaluator | Quality assurance |
| **Human-in-the-Loop** | Manual Evaluation | Human verification |
| **Full Audit Trail** | Interaction Logs | Complete transparency |

## Data Flow

```
User Input 
  ↓
Load Data 
  ↓
Apply Selected Strategy 
  ↓
Score All Songs 
  ↓
Apply Diversity Penalties 
  ↓
Rank by Score 
  ↓
Generate Recommendations 
  ↓
(Optional) AI-Powered Explanations via Claude Agent 
  ↓
Human Review & Feedback Loop 
  ↓
Persistent Logging
```

## Testing Architecture

The system includes an automated evaluation component:

1. **Predefined Test Profiles**: 6 user personas (Upbeat Pop Lover, Classical Purist, etc.)
2. **RecommendationEvaluator**: Runs the full pipeline on each profile
3. **Quality Checks**: Verifies genre match, mood match, diversity
4. **Metrics Computation**: Pass rate, average confidence, quality scores
5. **Results Logging**: Saves to EVALUATION_SUMMARY.md

## Related Files

- `../README.md` - Main project documentation
- `../app.py` - Streamlit UI implementation
- `../src/recommender.py` - Core recommendation logic
- `../src/agent.py` - Claude agent implementation
- `../src/evaluation.py` - Test harness and evaluator
