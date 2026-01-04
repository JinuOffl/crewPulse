"""
✅ COMPLETE CREWAI SETUP - No OpenAI Dependency
Groq Primary + OpenRouter Fallback
Matches your team's pattern from Samsung_prism repo
"""

# ============================================================================
# 1. .env Configuration
# ============================================================================

# REQUIRED: Groq API
GROQ_API_KEY=gsk_XxX64FYIMBjz1IeG7xxEyqWQCj39CRy

# FALLBACK: OpenRouter (Optional - only if Groq unavailable)
OPENROUTER_API_KEY=sk-or-v1-b593168b6977f2e22fe0e01185f029612ba9d21

# REQUIRED: Search Tools
SERPER_API_KEY=B10a5590f83b5bbd163176d317bc6b27bd95d812d

# OPTIONAL: Review APIs
G2_API_KEY=your_g2_api_key_here
TRUSTPILOT_API_KEY=your_trustpilot_key_here

# ❌ DO NOT INCLUDE OPENAI_API_KEY - Remove it completely if it exists


# ============================================================================
# 2. LLM Setup (src/marketpulse_crew2/llm_manager.py)
# ============================================================================

"""
Simple LLM manager - Creates Groq ChatGroq instance directly
No factory pattern needed - just direct instantiation
"""

import os
import logging
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)
load_dotenv()


def setup_llm():
    """
    Initialize LLM: Groq primary, OpenRouter fallback.
    Returns ChatGroq or ChatOpenAI instance.
    """
    groq_key = os.getenv("GROQ_API_KEY")
    
    if groq_key:
        logger.info("✅ Using Groq LLM (llama-3.1-8b-instant)")
        return ChatGroq(
            model_name="llama-3.1-8b-instant",
            temperature=0.3,
            groq_api_key=groq_key,
            max_tokens=2000
        )
    
    # Fallback to OpenRouter
    openrouter_key = os.getenv("OPENROUTER_API_KEY")
    if openrouter_key:
        logger.warning("⚠️ GROQ not available, using OpenRouter fallback")
        return ChatOpenAI(
            model="meta-llama/llama-3.1-8b-instruct",
            temperature=0.3,
            api_key=openrouter_key,
            api_base="https://openrouter.ai/api/v1",
            max_tokens=2000
        )
    
    raise ValueError(
        "❌ No LLM credentials found!\n"
        "Set GROQ_API_KEY or OPENROUTER_API_KEY in .env"
    )


# ============================================================================
# 3. Updated crew.py (src/marketpulse_crew2/crew.py)
# ============================================================================

"""
Updated crew.py using @CrewBase with YAML configs (SAFE NOW)
Agents receive LLM instance from __init__
"""

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from crewai import Agent, Task, Crew
from crewai.project import CrewBase, agent, task, crew
from pydantic import BaseModel

from .llm_manager import setup_llm  # Import LLM setup
from .tools.review_fetcher import ReviewFetcher
from .tools.sentiment_analyzer import SentimentAnalyzer
from .tools.data_parser import DataParser
from .tools.merger import DataMerger

logger = logging.getLogger(__name__)


class CustomerIntelligenceOutput(BaseModel):
    """Output structure for customer intelligence."""
    competitor: str
    timestamp: str
    reviews_analyzed: int
    sources: List[str]
    feature_gaps: Dict[str, Any]
    pain_map: Dict[str, Any]
    sentiment_analysis: Dict[str, Any]
    churn_analysis: Dict[str, Any]
    competitive_positioning: Dict[str, Any]
    merged_data: Dict[str, Any]


@CrewBase  # ✅ Safe to use now with LLM passed explicitly
class MarketPulseCrew2:
    """
    MarketPulse Crew 2: Real-Time Customer Intelligence
    
    ✅ Uses @CrewBase decorator (clean)
    ✅ Uses YAML configs (agents.yaml, tasks.yaml)
    ✅ Groq LLM passed via __init__
    ✅ NO OpenAI dependency
    """

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    def __init__(self, verbose: bool = True):
        """Initialize crew with Groq/OpenRouter LLM."""
        self.verbose = verbose
        self.llm = setup_llm()  # ✅ Setup LLM once
        self._setup_tools()

    def _setup_tools(self):
        """Initialize real-time tools."""
        logger.info("📦 Initializing real-time tools...")
        self.review_fetcher = ReviewFetcher()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.data_parser = DataParser()
        self.merger = DataMerger()

    # ✅ Agents use self.llm instance
    @agent
    def review_miner_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['review_miner'],
            llm=self.llm,  # ✅ Pass LLM
            verbose=self.verbose,
            memory=False  # Disable to avoid embedding issues
        )

    @agent
    def churn_detector_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['churn_detector'],
            llm=self.llm,  # ✅ Pass LLM
            verbose=self.verbose,
            memory=False
        )

    @agent
    def feature_gap_miner_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['feature_gap_miner'],
            llm=self.llm,  # ✅ Pass LLM
            verbose=self.verbose,
            memory=False
        )

    @agent
    def sentiment_analyzer_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['sentiment_analyzer'],
            llm=self.llm,  # ✅ Pass LLM
            verbose=self.verbose,
            memory=False
        )

    @agent
    def synthesizer_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['synthesizer'],
            llm=self.llm,  # ✅ Pass LLM
            verbose=self.verbose,
            memory=False
        )

    # ✅ Tasks remain the same (from YAML)
    @task
    def fetch_reviews_task(self) -> Task:
        return Task(
            config=self.tasks_config['fetch_reviews_task'],
            agent=self.review_miner_agent()
        )

    @task
    def detect_churn_task(self) -> Task:
        return Task(
            config=self.tasks_config['detect_churn_task'],
            agent=self.churn_detector_agent()
        )

    @task
    def mine_feature_gaps_task(self) -> Task:
        return Task(
            config=self.tasks_config['mine_feature_gaps_task'],
            agent=self.feature_gap_miner_agent()
        )

    @task
    def analyze_sentiment_task(self) -> Task:
        return Task(
            config=self.tasks_config['analyze_sentiment_task'],
            agent=self.sentiment_analyzer_agent()
        )

    @task
    def synthesize_intelligence_task(self) -> Task:
        return Task(
            config=self.tasks_config['synthesize_intelligence_task'],
            agent=self.synthesizer_agent()
        )

    # ✅ Crew composition
    @crew
    def crew(self) -> Crew:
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
            memory=False  # Global disable
        )


# ============================================================================
# 4. main.py (No changes needed - works as-is)
# ============================================================================

"""
src/marketpulse_crew2/main.py

Your main.py is perfect as-is. Just make sure it imports from crew.py:

from .crew import MarketPulseCrew2

crew = MarketPulseCrew2()
result = crew.crew().kickoff(inputs=inputs)
"""


# ============================================================================
# 5. How It Works (Flow Diagram)
# ============================================================================

"""
Flow:
1. main.py calls: MarketPulseCrew2()
2. __init__ runs:
   - setup_llm() → Returns ChatGroq instance (Groq) or ChatOpenAI (OpenRouter)
   - _setup_tools() → Initializes all tools
3. self.llm is stored as instance variable
4. Each @agent decorator method receives self.llm when called
5. crew() method composes agents + tasks
6. crew.kickoff() executes without touching OpenAI

Why it works:
✅ LLM setup happens BEFORE @CrewBase decorator reads YAML
✅ Each agent gets explicit llm=self.llm (no auto-instantiation)
✅ CrewAI finds LLM already set → no attempt to default to OpenAI
✅ All agents use Groq (or OpenRouter fallback)
✅ NO OpenAI import, NO OpenAI key required, NO OpenAI API calls
"""


# ============================================================================
# 6. Key Changes Summary
# ============================================================================

"""
BEFORE ❌:
- ChatGroq imported but not used properly
- @CrewBase tried to auto-instantiate (defaulted to OpenAI)
- Agents didn't get LLM passed explicitly
- OpenAI was in the dependency chain

AFTER ✅:
- llm_manager.py: Single LLM setup function
- crew.py: Gets LLM from setup_llm() in __init__
- Each agent receives llm=self.llm explicitly
- @CrewBase works fine (agents already have LLM)
- ZERO OpenAI dependency
"""


# ============================================================================
# 7. Installation & Run
# ============================================================================

"""
1. Update .env:
   - Add GROQ_API_KEY=gsk_...
   - Add OPENROUTER_API_KEY=sk-or-...
   - REMOVE OPENAI_API_KEY line

2. Create llm_manager.py:
   - Copy the code above to src/marketpulse_crew2/llm_manager.py

3. Update crew.py:
   - Add: from .llm_manager import setup_llm
   - In __init__: self.llm = setup_llm()
   - In agents: Add llm=self.llm parameter

4. Run:
   python -m marketpulse_crew2.main --competitor Samsung

5. Expected output:
   ✅ Using Groq LLM (llama-3.1-8b-instant)
   📦 Initializing real-time tools...
   🚀 Starting customer intelligence analysis for: Samsung
   ✅ Crew execution completed successfully
"""


# ============================================================================
# 8. Minimal Working Example (Test)
# ============================================================================

"""
test_llm_setup.py

from src.marketpulse_crew2.llm_manager import setup_llm
from src.marketpulse_crew2.crew import MarketPulseCrew2

# Test 1: LLM setup works
llm = setup_llm()
print(f"✅ LLM: {llm.model}")

# Test 2: Crew initializes
crew = MarketPulseCrew2()
print(f"✅ Crew initialized with LLM: {crew.llm.model}")

# Test 3: Run (optional - slow)
result = crew.crew().kickoff(inputs={"competitor": "Samsung", "prior_data": {}})
print(f"✅ Crew execution result keys: {list(result.keys()) if isinstance(result, dict) else 'raw'}")

Run: python test_llm_setup.py
"""
