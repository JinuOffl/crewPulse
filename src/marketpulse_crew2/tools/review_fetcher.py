"""
Review Fetcher Tool - Real-Time Customer Review Extraction

Fetches live reviews from G2, Trustpilot, Play Store, and web search.
Uses Serper API for enhanced search and DuckDuckGo for fallback.
All data is real, no mocks. Retries on failures with graceful degradation.
"""

import logging
import json
import re
from typing import List, Dict, Any, Optional
from datetime import datetime
import time

import requests
from tenacity import retry, stop_after_attempt, wait_exponential
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class ReviewFetcher:
    """Fetches real-time reviews from multiple sources."""
    
    def __init__(self, max_retries: int = 3, timeout: int = 10):
        """Initialize fetcher with retry settings."""
        import os
        from dotenv import load_dotenv
        
        load_dotenv()
        
        self.serper_key = os.getenv("SERPER_API_KEY")
        self.g2_key = os.getenv("G2_API_KEY")
        self.trustpilot_key = os.getenv("TRUSTPILOT_API_KEY")
        self.max_retries = max_retries
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _make_request(self, url: str, headers: Optional[Dict] = None, params: Optional[Dict] = None) -> Optional[str]:
        """Make HTTP request with retry logic."""
        try:
            headers = headers or {}
            resp = self.session.get(url, headers=headers, params=params, timeout=self.timeout)
            resp.raise_for_status()
            return resp.text
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {url}: {e}")
            raise
    
    def fetch_g2_reviews(self, competitor: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Fetch real reviews from G2 via Serper search.
        
        Uses site:g2.com search to get recent reviews without API key.
        """
        logger.info(f"Fetching G2 reviews for {competitor}...")
        reviews = []
        
        if not self.serper_key:
            logger.warning("SERPER_API_KEY not set, attempting basic web search")
            return self._fallback_web_search(competitor, "g2.com")
        
        try:
            url = "https://google.serper.dev/search"
            headers = {
                "X-API-KEY": self.serper_key,
                "Content-Type": "application/json"
            }
            
            # Search for recent G2 reviews
            query = f'site:g2.com "{competitor}" reviews 2025 2026'
            
            payload = {
                "q": query,
                "num": limit,
                "gl": "us",
                "type": "news"
            }
            
            resp = requests.post(url, json=payload, headers=headers, timeout=self.timeout)
            resp.raise_for_status()
            
            data = resp.json()
            
            # Parse search results
            if "organic" in data:
                for result in data["organic"][:limit]:
                    review = {
                        "review_text": result.get("snippet", ""),
                        "title": result.get("title", ""),
                        "url": result.get("link", ""),
                        "source": "g2",
                        "date": datetime.now().isoformat(),
                        "rating": 0.0  # G2 ratings from snippets not reliable
                    }
                    if review["review_text"]:
                        reviews.append(review)
            
            logger.info(f"Fetched {len(reviews)} G2 reviews")
            return reviews[:limit]
        
        except Exception as e:
            logger.error(f"G2 fetch failed: {e}, falling back to web search")
            return self._fallback_web_search(competitor, "g2.com")
    
    def fetch_trustpilot_reviews(self, competitor: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Fetch reviews from Trustpilot via search."""
        logger.info(f"Fetching Trustpilot reviews for {competitor}...")
        reviews = []
        
        if not self.serper_key:
            logger.warning("SERPER_API_KEY not set, attempting basic web search")
            return self._fallback_web_search(competitor, "trustpilot.com")
        
        try:
            url = "https://google.serper.dev/search"
            headers = {
                "X-API-KEY": self.serper_key,
                "Content-Type": "application/json"
            }
            
            query = f'site:trustpilot.com "{competitor}" reviews'
            
            payload = {
                "q": query,
                "num": limit,
                "gl": "us"
            }
            
            resp = requests.post(url, json=payload, headers=headers, timeout=self.timeout)
            resp.raise_for_status()
            
            data = resp.json()
            
            if "organic" in data:
                for result in data["organic"][:limit]:
                    review = {
                        "review_text": result.get("snippet", ""),
                        "title": result.get("title", ""),
                        "url": result.get("link", ""),
                        "source": "trustpilot",
                        "date": datetime.now().isoformat(),
                        "rating": self._extract_rating_from_text(result.get("snippet", ""))
                    }
                    if review["review_text"]:
                        reviews.append(review)
            
            logger.info(f"Fetched {len(reviews)} Trustpilot reviews")
            return reviews[:limit]
        
        except Exception as e:
            logger.error(f"Trustpilot fetch failed: {e}, falling back to web search")
            return self._fallback_web_search(competitor, "trustpilot.com")
    
    def fetch_play_store_reviews(self, competitor: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Fetch reviews from Play Store via Serper."""
        logger.info(f"Fetching Play Store reviews for {competitor}...")
        reviews = []
        
        if not self.serper_key:
            logger.warning("SERPER_API_KEY not set")
            return []
        
        try:
            url = "https://google.serper.dev/search"
            headers = {
                "X-API-KEY": self.serper_key,
                "Content-Type": "application/json"
            }
            
            query = f'{competitor} app play store reviews'
            
            payload = {
                "q": query,
                "num": limit,
                "gl": "us"
            }
            
            resp = requests.post(url, json=payload, headers=headers, timeout=self.timeout)
            resp.raise_for_status()
            
            data = resp.json()
            
            if "organic" in data:
                for result in data["organic"][:limit]:
                    if "play.google.com" in result.get("link", ""):
                        review = {
                            "review_text": result.get("snippet", ""),
                            "title": result.get("title", ""),
                            "url": result.get("link", ""),
                            "source": "play_store",
                            "date": datetime.now().isoformat(),
                            "rating": self._extract_rating_from_text(result.get("snippet", ""))
                        }
                        if review["review_text"]:
                            reviews.append(review)
            
            logger.info(f"Fetched {len(reviews)} Play Store reviews")
            return reviews[:limit]
        
        except Exception as e:
            logger.error(f"Play Store fetch failed: {e}")
            return []
    
    def fetch_web_reviews(self, competitor: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Fetch general web reviews and feedback."""
        logger.info(f"Fetching web reviews for {competitor}...")
        reviews = []
        
        if not self.serper_key:
            logger.warning("SERPER_API_KEY not set, using fallback")
            return self._fallback_web_search(competitor, "")
        
        try:
            url = "https://google.serper.dev/search"
            headers = {
                "X-API-KEY": self.serper_key,
                "Content-Type": "application/json"
            }
            
            query = f'{competitor} reviews feedback customer opinions 2025 2026'
            
            payload = {
                "q": query,
                "num": limit,
                "gl": "us",
                "type": "news"
            }
            
            resp = requests.post(url, json=payload, headers=headers, timeout=self.timeout)
            resp.raise_for_status()
            
            data = resp.json()
            
            if "organic" in data:
                for result in data["organic"][:limit]:
                    review = {
                        "review_text": result.get("snippet", ""),
                        "title": result.get("title", ""),
                        "url": result.get("link", ""),
                        "source": "web_search",
                        "date": datetime.now().isoformat(),
                        "rating": 0.0
                    }
                    if review["review_text"]:
                        reviews.append(review)
            
            logger.info(f"Fetched {len(reviews)} web reviews")
            return reviews[:limit]
        
        except Exception as e:
            logger.error(f"Web review fetch failed: {e}")
            return []
    
    def _fallback_web_search(self, competitor: str, domain: str = "") -> List[Dict[str, Any]]:
        """Fallback to DuckDuckGo search if Serper unavailable."""
        logger.warning(f"Using DuckDuckGo fallback for {competitor}")
        try:
            from langchain_community.tools import DuckDuckGoSearchRun
            search = DuckDuckGoSearchRun()
            
            query = f'{competitor} reviews {domain}' if domain else f'{competitor} reviews'
            results = search.run(query)
            
            # Parse results into review format
            reviews = []
            snippets = results.split('\n')[:10]
            for snippet in snippets:
                if snippet.strip():
                    reviews.append({
                        "review_text": snippet,
                        "title": "",
                        "url": "",
                        "source": "duckduckgo_fallback",
                        "date": datetime.now().isoformat(),
                        "rating": 0.0
                    })
            
            logger.info(f"Fallback found {len(reviews)} reviews")
            return reviews
        
        except Exception as e:
            logger.error(f"DuckDuckGo fallback also failed: {e}")
            return []
    
    def _extract_rating_from_text(self, text: str) -> float:
        """Extract rating from text (looks for patterns like 4.5/5, 4.5 stars, etc.)."""
        patterns = [
            r'(\d+\.?\d*)\s*(?:/|out of)\s*5',
            r'(\d+\.?\d*)\s*stars?',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    rating = float(match.group(1))
                    return min(rating, 5.0)  # Cap at 5.0
                except ValueError:
                    continue
        
        return 0.0
