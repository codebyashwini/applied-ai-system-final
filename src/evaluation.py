"""
Test harness for evaluating agent reliability and recommendation quality.
Runs agent on predefined user profiles and measures performance.
"""

import json
import logging
from typing import Dict, List, Tuple
from src.recommender import recommend_songs, load_songs, BalancedStrategy
from src.agent import RecommendationAgent

logger = logging.getLogger(__name__)


class RecommendationEvaluator:
    """Evaluate recommendation agent quality across test cases."""

    def __init__(self, songs: List[Dict], agent: RecommendationAgent):
        self.songs = songs
        self.agent = agent
        self.agent.initialize_retriever(songs)
        self.results = []

    def run_test_suite(self) -> Dict:
        """Run agent on predefined user profiles and collect metrics."""
        test_profiles = self._get_test_profiles()
        suite_results = {
            "total_tests": len(test_profiles),
            "passed": 0,
            "failed": 0,
            "test_results": [],
            "metrics": {}
        }

        for profile in test_profiles:
            result = self._evaluate_profile(profile)
            suite_results["test_results"].append(result)

            if result["passed"]:
                suite_results["passed"] += 1
            else:
                suite_results["failed"] += 1

        # Compute aggregate metrics
        suite_results["metrics"] = self._compute_metrics(suite_results["test_results"])
        suite_results["pass_rate"] = suite_results["passed"] / suite_results["total_tests"]

        return suite_results

    def _evaluate_profile(self, profile: Dict) -> Dict:
        """Evaluate agent on a single user profile."""
        profile_name = profile["name"]
        user_prefs = profile["preferences"]

        try:
            # Get recommendations from rule-based system
            recommendations = recommend_songs(
                user_prefs, self.songs, k=5, strategy=BalancedStrategy(), use_diversity=True
            )

            # Analyze with Claude agent
            explanations = self.agent.analyze_recommendations(user_prefs, recommendations, k=3)

            # Evaluate quality
            quality_checks = self._check_quality(user_prefs, recommendations, explanations)

            return {
                "profile_name": profile_name,
                "user_prefs": user_prefs,
                "recommendations_count": len(recommendations),
                "explanations_count": len(explanations),
                "quality_checks": quality_checks,
                "passed": all(quality_checks.values()),
                "confidence_avg": sum(e.confidence for e in explanations) / len(explanations) if explanations else 0,
                "top_recommendation": {
                    "title": recommendations[0][0]["title"],
                    "artist": recommendations[0][0]["artist"],
                    "score": recommendations[0][1]
                } if recommendations else None
            }

        except Exception as e:
            return {
                "profile_name": profile_name,
                "user_prefs": user_prefs,
                "passed": False,
                "error": str(e)
            }

    def _check_quality(
        self, user_prefs: Dict, recommendations: List, explanations: List
    ) -> Dict:
        """Check if recommendations meet quality thresholds."""
        checks = {
            "has_recommendations": len(recommendations) > 0,
            "has_explanations": len(explanations) > 0,
            "genre_match": self._check_genre_match(user_prefs, recommendations),
            "mood_match": self._check_mood_match(user_prefs, recommendations),
            "confidence_acceptable": self._check_confidence(explanations),
            "diversity_ok": self._check_diversity(recommendations)
        }
        return checks

    @staticmethod
    def _check_genre_match(user_prefs: Dict, recommendations: List) -> bool:
        """Check if at least one recommendation matches the user's genre."""
        target_genre = user_prefs.get("genre")
        for song, _, _ in recommendations[:3]:
            if song.get("genre") == target_genre:
                return True
        return False

    @staticmethod
    def _check_mood_match(user_prefs: Dict, recommendations: List) -> bool:
        """Check if at least one recommendation matches the user's mood."""
        target_mood = user_prefs.get("mood")
        for song, _, _ in recommendations[:3]:
            if song.get("mood") == target_mood:
                return True
        return False

    @staticmethod
    def _check_confidence(explanations: List) -> bool:
        """Check if average confidence is acceptable (>50%)."""
        if not explanations:
            return False
        avg_confidence = sum(e.confidence for e in explanations) / len(explanations)
        return avg_confidence > 50

    @staticmethod
    def _check_diversity(recommendations: List) -> bool:
        """Check if recommendations have some genre/artist diversity."""
        if len(recommendations) < 2:
            return True

        genres = set()
        artists = set()
        for song, _, _ in recommendations:
            genres.add(song.get("genre"))
            artists.add(song.get("artist"))

        # Require at least 2 different genres or artists
        return len(genres) >= 2 or len(artists) >= 3

    @staticmethod
    def _compute_metrics(test_results: List[Dict]) -> Dict:
        """Compute aggregate quality metrics."""
        metrics = {
            "avg_confidence": 0,
            "genre_match_rate": 0,
            "mood_match_rate": 0,
            "diversity_rate": 0,
            "avg_recommendations": 0
        }

        if not test_results:
            return metrics

        total = len(test_results)
        total_confidence = 0
        genre_matches = 0
        mood_matches = 0
        diversity_ok = 0
        total_recs = 0

        for result in test_results:
            if "error" in result:
                continue

            checks = result.get("quality_checks", {})
            genre_matches += checks.get("genre_match", False)
            mood_matches += checks.get("mood_match", False)
            diversity_ok += checks.get("diversity_ok", False)
            total_recs += result.get("recommendations_count", 0)
            total_confidence += result.get("confidence_avg", 0)

        valid_results = total - sum(1 for r in test_results if "error" in r)
        if valid_results > 0:
            metrics["avg_confidence"] = total_confidence / valid_results
            metrics["genre_match_rate"] = genre_matches / valid_results
            metrics["mood_match_rate"] = mood_matches / valid_results
            metrics["diversity_rate"] = diversity_ok / valid_results
            metrics["avg_recommendations"] = total_recs / valid_results

        return metrics

    @staticmethod
    def _get_test_profiles() -> List[Dict]:
        """Return predefined test user profiles."""
        return [
            {
                "name": "High-Energy Pop Lover",
                "preferences": {
                    "genre": "pop",
                    "mood": "happy",
                    "energy": 0.9,
                    "valence": 0.85,
                    "danceability": 0.8,
                    "prefer_popular": True
                }
            },
            {
                "name": "Chill Lofi Student",
                "preferences": {
                    "genre": "lofi",
                    "mood": "chill",
                    "energy": 0.35,
                    "valence": 0.6,
                    "danceability": 0.6,
                    "prefer_popular": False
                }
            },
            {
                "name": "Intense Rocker",
                "preferences": {
                    "genre": "rock",
                    "mood": "intense",
                    "energy": 0.9,
                    "valence": 0.45,
                    "danceability": 0.65,
                    "prefer_popular": False
                }
            },
            {
                "name": "Balanced Explorer",
                "preferences": {
                    "genre": "indie pop",
                    "mood": "relaxed",
                    "energy": 0.5,
                    "valence": 0.7,
                    "danceability": 0.6,
                    "prefer_popular": False
                }
            },
            {
                "name": "Classical + High Energy",
                "preferences": {
                    "genre": "classical",
                    "mood": "sophisticated",
                    "energy": 0.7,
                    "valence": 0.6,
                    "danceability": 0.2,
                    "prefer_popular": False
                }
            }
        ]

    def print_report(self, suite_results: Dict):
        """Print human-readable evaluation report."""
        print("\n" + "="*80)
        print("RECOMMENDATION AGENT EVALUATION REPORT")
        print("="*80)

        print(f"\nTest Summary:")
        print(f"  Total Tests: {suite_results['total_tests']}")
        print(f"  Passed: {suite_results['passed']}")
        print(f"  Failed: {suite_results['failed']}")
        print(f"  Pass Rate: {suite_results['pass_rate']:.1%}")

        print(f"\nAggregate Metrics:")
        metrics = suite_results["metrics"]
        print(f"  Average Confidence: {metrics['avg_confidence']:.1f}%")
        print(f"  Genre Match Rate: {metrics['genre_match_rate']:.1%}")
        print(f"  Mood Match Rate: {metrics['mood_match_rate']:.1%}")
        print(f"  Diversity Rate: {metrics['diversity_rate']:.1%}")
        print(f"  Avg Recommendations: {metrics['avg_recommendations']:.1f}")

        print(f"\nDetailed Results:")
        for result in suite_results["test_results"]:
            status = "✓ PASS" if result.get("passed") else "✗ FAIL"
            print(f"\n{status} - {result['profile_name']}")
            if "error" in result:
                print(f"     Error: {result['error']}")
            else:
                print(f"     Confidence: {result['confidence_avg']:.1f}%")
                print(f"     Top Pick: {result['top_recommendation']['title']}")
                checks = result.get("quality_checks", {})
                print(f"     Genre Match: {'✓' if checks.get('genre_match') else '✗'}")
                print(f"     Mood Match: {'✓' if checks.get('mood_match') else '✗'}")

        print("\n" + "="*80)
