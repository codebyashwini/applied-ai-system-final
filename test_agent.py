#!/usr/bin/env python3
"""
Evaluation script: Run the Claude-powered recommendation agent on test profiles.
Tests agentic workflow, RAG integration, and recommendation quality.

Usage:
    python test_agent.py

Requirements:
    - ANTHROPIC_API_KEY environment variable set
    - anthropic package installed (pip install anthropic)
"""

import logging
import os
from src.recommender import load_songs
from src.agent import RecommendationAgent
from src.evaluation import RecommendationEvaluator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Run agent evaluation suite."""
    try:
        # Check API key
        if not os.getenv("ANTHROPIC_API_KEY"):
            print("ERROR: ANTHROPIC_API_KEY not set.")
            print("Set it with: export ANTHROPIC_API_KEY='your-api-key'")
            return

        print("Loading songs...")
        songs = load_songs("data/songs.csv")
        print(f"Loaded {len(songs)} songs.\n")

        # Initialize agent
        print("Initializing Claude agent...")
        agent = RecommendationAgent(
            interaction_log_path="ai_interactions.md"
        )
        print("Agent initialized.\n")

        # Run evaluation suite
        print("Running evaluation suite on 5 test profiles...")
        print("-" * 80)
        evaluator = RecommendationEvaluator(songs, agent)
        suite_results = evaluator.run_test_suite()

        # Print report
        evaluator.print_report(suite_results)

        # Save results to JSON
        import json
        with open("evaluation_results.json", "w") as f:
            # Convert non-serializable objects
            results_copy = suite_results.copy()
            results_copy["test_results"] = [
                {k: v for k, v in r.items() if k not in ["quality_checks"]}
                for r in results_copy["test_results"]
            ]
            json.dump(results_copy, f, indent=2)
        print(f"\nDetailed results saved to evaluation_results.json")

        # Check if all tests passed
        if suite_results["pass_rate"] == 1.0:
            print("\n✓ All tests passed!")
            return 0
        else:
            print(f"\n⚠ Some tests failed. Pass rate: {suite_results['pass_rate']:.1%}")
            return 1

    except Exception as e:
        logger.error(f"Error during evaluation: {e}", exc_info=True)
        print(f"\nERROR: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
