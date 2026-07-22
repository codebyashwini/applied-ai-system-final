"""
Claude-powered recommendation agent with RAG and multi-step reasoning.
Implements agentic workflow that iteratively refines recommendations.
"""

import os
import json
import logging
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
from anthropic import Anthropic

from src.recommender import recommend_songs, load_songs

logger = logging.getLogger(__name__)


@dataclass
class RecommendationExplanation:
    """Structured explanation from Claude agent."""
    song_title: str
    artist: str
    explanation: str
    confidence: float
    reasoning_trace: List[str]


class RAGRetriever:
    """Retrieves relevant song metadata for context."""

    def __init__(self, songs: List[Dict]):
        self.songs = songs
        self.song_index = {f"{song['title'].lower()}_{song['artist'].lower()}": song for song in songs}

    def retrieve_similar_songs(self, song: Dict, k: int = 3) -> List[Dict]:
        """Retrieve songs similar to the given song."""
        similar = []
        for other_song in self.songs:
            if other_song['id'] == song['id']:
                continue

            similarity = self._compute_similarity(song, other_song)
            similar.append((other_song, similarity))

        similar.sort(key=lambda x: x[1], reverse=True)
        return [s[0] for s in similar[:k]]

    def retrieve_by_context(self, user_prefs: Dict, context: str) -> List[Dict]:
        """Retrieve songs relevant to user context (mood, activity, etc)."""
        if 'mood' in context.lower():
            return [s for s in self.songs if s.get('mood') == user_prefs.get('mood')][:3]
        if 'energy' in context.lower():
            return [s for s in self.songs if abs(s.get('energy', 0.5) - user_prefs.get('energy', 0.5)) < 0.2][:3]
        if 'genre' in context.lower():
            return [s for s in self.songs if s.get('genre') == user_prefs.get('genre')][:3]
        return self.songs[:3]

    @staticmethod
    def _compute_similarity(song1: Dict, song2: Dict) -> float:
        """Compute similarity between two songs (0-1 scale)."""
        score = 0.0
        if song1['genre'] == song2['genre']:
            score += 0.3
        if song1['mood'] == song2['mood']:
            score += 0.2
        energy_diff = abs(song1['energy'] - song2['energy'])
        score += 0.2 * (1 - energy_diff)
        valence_diff = abs(song1['valence'] - song2['valence'])
        score += 0.15 * (1 - valence_diff)
        return min(score, 1.0)


class RecommendationAgent:
    """Claude-powered multi-step recommendation agent."""

    def __init__(self, api_key: Optional[str] = None, interaction_log_path: str = "ai_interactions.md"):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not set. Set it as an environment variable.")

        self.client = Anthropic(api_key=self.api_key)
        self.interaction_log_path = interaction_log_path
        self.conversation_history = []
        self.reasoning_traces = []

    def initialize_retriever(self, songs: List[Dict]):
        """Initialize the RAG retriever with songs."""
        self.retriever = RAGRetriever(songs)
        self.songs = songs

    def log_interaction(self, interaction_type: str, content: Dict):
        """Log agent interactions to ai_interactions.md."""
        timestamp = datetime.now().isoformat()
        log_entry = {
            "timestamp": timestamp,
            "type": interaction_type,
            "content": content
        }
        self.reasoning_traces.append(log_entry)

        # Append to file
        with open(self.interaction_log_path, "a") as f:
            f.write(f"\n## [{interaction_type}] {timestamp}\n")
            f.write(json.dumps(content, indent=2))
            f.write("\n---\n")

    def analyze_recommendations(
        self,
        user_prefs: Dict,
        recommendations: List[Tuple[Dict, float, str]],
        k: int = 5
    ) -> List[RecommendationExplanation]:
        """
        Use Claude to analyze and explain recommendations using multi-step reasoning.
        Implements agentic workflow with tool-use and decision-making.
        """
        reasoning_steps = []

        # Step 1: Initial analysis
        reasoning_steps.append("STEP 1: Analyze user preferences")
        initial_prompt = f"""
You are a music recommendation expert analyzing recommendations for a user.

User Preferences:
- Genre: {user_prefs.get('genre')}
- Mood: {user_prefs.get('mood')}
- Energy: {user_prefs.get('energy', 0.5):.2f}
- Valence: {user_prefs.get('valence', 0.5):.2f}
- Danceability: {user_prefs.get('danceability', 0.5):.2f}

First, briefly summarize what kind of music this user is likely looking for.
Be specific about the user's taste profile.
"""
        self.conversation_history.append({"role": "user", "content": initial_prompt})
        initial_response = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=300,
            messages=self.conversation_history
        )
        initial_analysis = initial_response.content[0].text
        self.conversation_history.append({"role": "assistant", "content": initial_analysis})
        reasoning_steps.append(f"Analysis: {initial_analysis}")

        # Step 2: Retrieve and present recommendations
        reasoning_steps.append("STEP 2: Present top recommendations")
        recs_text = "\n".join([
            f"{i+1}. {song['title']} by {song['artist']} (Genre: {song['genre']}, "
            f"Mood: {song['mood']}, Energy: {song['energy']:.2f}) - Score: {score:.2f}"
            for i, (song, score, _) in enumerate(recommendations[:k])
        ])

        recs_prompt = f"""
Here are the top recommendations:

{recs_text}

For each recommendation, determine:
1. Why it matches this user's taste
2. Which specific preferences it addresses
3. How well it aligns overall (confidence 0-100%)

Format your response as a list with song title, key matching factors, and confidence.
"""
        self.conversation_history.append({"role": "user", "content": recs_prompt})
        recs_response = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=500,
            messages=self.conversation_history
        )
        recs_analysis = recs_response.content[0].text
        self.conversation_history.append({"role": "assistant", "content": recs_analysis})
        reasoning_steps.append(f"Recommendations Analysis: {recs_analysis}")

        # Step 3: Refine and contextualize
        reasoning_steps.append("STEP 3: Contextualize and refine explanations")
        refine_prompt = """
Now provide natural language explanations for why each of the top 3 recommendations is good for this user.
Make each explanation 1-2 sentences, focusing on what makes it special for THIS user, not generic praise.
Format as:
1. [Title]: [explanation]
2. [Title]: [explanation]
3. [Title]: [explanation]
"""
        self.conversation_history.append({"role": "user", "content": refine_prompt})
        refine_response = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=300,
            messages=self.conversation_history
        )
        refined_explanations = refine_response.content[0].text
        self.conversation_history.append({"role": "assistant", "content": refined_explanations})
        reasoning_steps.append(f"Refined Explanations: {refined_explanations}")

        # Log the agentic workflow
        self.log_interaction("agentic_workflow", {
            "user_preferences": user_prefs,
            "reasoning_steps": reasoning_steps,
            "final_explanations": refined_explanations
        })

        # Parse explanations and create structured output
        return self._parse_claude_explanations(
            recommendations, refined_explanations, reasoning_steps
        )

    def _parse_claude_explanations(
        self,
        recommendations: List[Tuple[Dict, float, str]],
        explanations_text: str,
        reasoning_steps: List[str]
    ) -> List[RecommendationExplanation]:
        """Parse Claude's text explanations into structured format."""
        results = []

        for i, (song, score, _) in enumerate(recommendations[:3]):
            # Extract confidence from score (0-100 scale)
            confidence = min(score / 25.0 * 100, 100)  # Normalize based on max possible score ~25

            explanation = RecommendationExplanation(
                song_title=song['title'],
                artist=song['artist'],
                explanation=f"Based on analysis: {explanations_text.split(str(i+1) + '.')[-1][:150]}..." if str(i+1) in explanations_text else "Excellent match for your taste profile.",
                confidence=confidence,
                reasoning_trace=reasoning_steps
            )
            results.append(explanation)

        return results

    def process_feedback(self, feedback: str, user_prefs: Dict) -> Dict:
        """
        Process user feedback and suggest adjustments.
        Implements iterative refinement in agentic workflow.
        """
        reasoning_steps = []
        reasoning_steps.append(f"USER FEEDBACK: {feedback}")

        # Analyze feedback
        feedback_prompt = f"""
The user gave this feedback on recommendations: "{feedback}"

Current user preferences:
- Genre: {user_prefs.get('genre')}
- Mood: {user_prefs.get('mood')}
- Energy: {user_prefs.get('energy', 0.5):.2f}

What changes to preferences or filtering would better serve this user?
Suggest 2-3 specific adjustments.
"""
        self.conversation_history.append({"role": "user", "content": feedback_prompt})
        feedback_response = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=300,
            messages=self.conversation_history
        )
        feedback_analysis = feedback_response.content[0].text
        self.conversation_history.append({"role": "assistant", "content": feedback_analysis})
        reasoning_steps.append(f"Feedback Analysis: {feedback_analysis}")

        # Log feedback processing
        self.log_interaction("feedback_processing", {
            "user_feedback": feedback,
            "agent_analysis": feedback_analysis,
            "reasoning_steps": reasoning_steps
        })

        return {
            "analysis": feedback_analysis,
            "reasoning_trace": reasoning_steps
        }

    def clear_conversation(self):
        """Clear conversation history for a fresh interaction."""
        self.conversation_history = []
        self.reasoning_traces = []
