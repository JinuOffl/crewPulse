"""
CrewAI Crew Definition for MarketPulse Crew 2
src/marketpulse_crew2/crew.py

✅ FINAL FIX: Uses CrewAI LLM class (NOT LangChain)
✅ Groq primary, no OpenAI
"""

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List

from crewai import Agent, Task, Crew
from crewai.project import CrewBase, agent, task, crew

from .llm_manager import setup_llm

logger = logging.getLogger(__name__)


@CrewBase
class MarketPulseCrew2:
    """
    MarketPulse Crew 2: Real-Time Customer Intelligence Crew
    
    Uses CrewAI's LLM class (has .call() method)
    Groq: groq/llama-3.1-8b-instant
    """

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    def __init__(self, verbose: bool = True):
        """Initialize crew with Groq LLM."""
        self.verbose = verbose
        self.llm = setup_llm()
        logger.info(f"MarketPulseCrew2 initialized with Groq LLM")

    # ============================================================================
    # AGENTS
    # ============================================================================

    @agent
    def review_miner_agent(self) -> Agent:
        """Agent responsible for fetching real-time reviews."""
        return Agent(
            config=self.agents_config['review_miner'],
            llm=self.llm,
            verbose=self.verbose,
            memory=False,
            max_iter=5,
            allow_delegation=False
        )

    @agent
    def churn_detector_agent(self) -> Agent:
        """Agent responsible for detecting churn signals."""
        return Agent(
            config=self.agents_config['churn_detector'],
            llm=self.llm,
            verbose=self.verbose,
            memory=False,
            max_iter=5,
            allow_delegation=False
        )

    @agent
    def feature_gap_miner_agent(self) -> Agent:
        """Agent responsible for mining feature gaps."""
        return Agent(
            config=self.agents_config['feature_gap_miner'],
            llm=self.llm,
            verbose=self.verbose,
            memory=False,
            max_iter=5,
            allow_delegation=False
        )

    @agent
    def sentiment_analyzer_agent(self) -> Agent:
        """Agent responsible for sentiment analysis."""
        return Agent(
            config=self.agents_config['sentiment_analyzer'],
            llm=self.llm,
            verbose=self.verbose,
            memory=False,
            max_iter=5,
            allow_delegation=False
        )

    @agent
    def synthesizer_agent(self) -> Agent:
        """Agent responsible for synthesizing outputs."""
        return Agent(
            config=self.agents_config['synthesizer'],
            llm=self.llm,
            verbose=self.verbose,
            memory=False,
            max_iter=3,
            allow_delegation=False
        )

    # ============================================================================
    # TASKS
    # ============================================================================

    @task
    def fetch_reviews_task(self) -> Task:
        """Task to fetch real-time reviews."""
        return Task(
            config=self.tasks_config['fetch_reviews_task'],
            agent=self.review_miner_agent(),
            output_file="outputs/reviews_raw.json"
        )

    @task
    def detect_churn_task(self) -> Task:
        """Task to detect churn signals."""
        return Task(
            config=self.tasks_config['detect_churn_task'],
            agent=self.churn_detector_agent(),
            output_file="outputs/churn_analysis.json"
        )

    @task
    def mine_feature_gaps_task(self) -> Task:
        """Task to mine feature gaps."""
        return Task(
            config=self.tasks_config['mine_feature_gaps_task'],
            agent=self.feature_gap_miner_agent(),
            output_file="outputs/feature_gaps.json"
        )

    @task
    def analyze_sentiment_task(self) -> Task:
        """Task to analyze sentiment."""
        return Task(
            config=self.tasks_config['analyze_sentiment_task'],
            agent=self.sentiment_analyzer_agent(),
            output_file="outputs/sentiment_analysis.json"
        )

    @task
    def synthesize_intelligence_task(self) -> Task:
        """Task to synthesize all outputs."""
        return Task(
            config=self.tasks_config['synthesize_intelligence_task'],
            agent=self.synthesizer_agent(),
            output_file="outputs/customer_intel.json"
        )

    # ============================================================================
    # CREW
    # ============================================================================

    @crew
    def crew(self) -> Crew:
        """Compose the crew with agents and tasks."""
        return Crew(
            agents=[
                self.review_miner_agent(),
                self.churn_detector_agent(),
                self.feature_gap_miner_agent(),
                self.sentiment_analyzer_agent(),
                self.synthesizer_agent(),
            ],
            tasks=[
                self.fetch_reviews_task(),
                self.detect_churn_task(),
                self.mine_feature_gaps_task(),
                self.analyze_sentiment_task(),
                self.synthesize_intelligence_task(),
            ],
            verbose=self.verbose,
            process="sequential",
            memory=False
        )

    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute crew and return structured output."""
        logger.info(f"Executing MarketPulse Crew 2 with inputs: {inputs}")
        
        try:
            result = self.crew().kickoff(inputs=inputs)
            
            if isinstance(result, str):
                try:
                    output = json.loads(result)
                except json.JSONDecodeError:
                    output = {"raw_output": result}
            else:
                output = result if isinstance(result, dict) else {"raw_output": str(result)}
            
            competitor = inputs.get("competitor", "Unknown")
            output.setdefault("competitor", competitor)
            output.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
            output.setdefault("sources", [])
            
            logger.info(f"Crew execution completed")
            return output
            
        except Exception as e:
            logger.error(f"Crew execution failed: {e}", exc_info=True)
            raise


if __name__ == "__main__":
    import sys
    
    competitor = sys.argv[1] if len(sys.argv) > 1 else "Samsung"
    crew_instance = MarketPulseCrew2(verbose=True)
    result = crew_instance.execute({
        "competitor": competitor,
        "prior_data": {}
    })
    
    print(json.dumps(result, indent=2))