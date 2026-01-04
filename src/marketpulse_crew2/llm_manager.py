"""
LLM Manager for MarketPulse Crew 2
src/marketpulse_crew2/llm_manager.py

Simple setup function that returns ChatGroq or ChatOpenAI instance.
No factory pattern - just straightforward initialization.
Groq primary + OpenRouter fallback (NO OpenAI)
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
    Initialize LLM: Groq primary with OpenRouter fallback.
    
    Returns:
        ChatGroq or ChatOpenAI instance ready for CrewAI agents
        
    Raises:
        ValueError: If neither GROQ_API_KEY nor OPENROUTER_API_KEY found
    """
    groq_key = os.getenv("GROQ_API_KEY")
    
    # Primary: Groq
    if groq_key:
        logger.info("SUCCESS: Using Groq LLM (openai/gpt-oss-20b)")
        return ChatGroq(
            model_name="openai/gpt-oss-20b",
            temperature=0.3,
            groq_api_key=groq_key,
            max_tokens=2000
        )
    
    # Fallback: OpenRouter
    openrouter_key = os.getenv("OPENROUTER_API_KEY")
    if openrouter_key:
        logger.warning("GROQ_API_KEY not found, using OpenRouter fallback")
        return ChatOpenAI(
            model="meta-llama/llama-3.1-8b-instruct",
            temperature=0.3,
            api_key=openrouter_key,
            base_url="https://openrouter.ai/api/v1",
            max_tokens=2000
        )
    
    # Error: No LLM available
    raise ValueError(
        "No LLM credentials found!\n"
        "Please set either:\n"
        "  - GROQ_API_KEY (recommended)\n"
        "  - OPENROUTER_API_KEY (fallback)\n"
        "in your .env file"
    )


def get_llm():
    """Alias for setup_llm()"""
    return setup_llm()


# Test the setup
if __name__ == "__main__":
    try:
        llm = setup_llm()
        print(f"SUCCESS: LLM Setup Successful")
        print(f"   Model: {llm.model if hasattr(llm, 'model') else 'Unknown'}")
        print(f"   Ready for CrewAI agents!")
    except ValueError as e:
        print(f"ERROR: {e}")