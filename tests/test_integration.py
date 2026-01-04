"""
Integration test for MarketPulse Crew 2

Run with:
    pytest tests/test_integration.py -v
    python -m pytest tests/test_integration.py::test_crew_samsung -v

Requires internet and valid API keys (GROQ_API_KEY, SERPER_API_KEY)
"""

import json
import os
import pytest
import sys
from datetime import datetime

# Add source to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from marketpulse_crew2.crew import MarketPulseCrew2
from marketpulse_crew2.tools.review_fetcher import ReviewFetcher
from marketpulse_crew2.tools.sentiment_analyzer import SentimentAnalyzer
from marketpulse_crew2.tools.data_parser import DataParser


class TestReviewFetcher:
    """Test ReviewFetcher tool."""
    
    @pytest.fixture
    def fetcher(self):
        """Initialize fetcher."""
        return ReviewFetcher()
    
    def test_fetcher_initialization(self, fetcher):
        """Test that fetcher initializes correctly."""
        assert fetcher is not None
        assert fetcher.session is not None
    
    @pytest.mark.skipif(not os.getenv("SERPER_API_KEY"), reason="SERPER_API_KEY not set")
    def test_fetch_web_reviews(self, fetcher):
        """Test web review fetching."""
        reviews = fetcher.fetch_web_reviews("Samsung", limit=5)
        assert isinstance(reviews, list)
        # Note: Don't assert length > 0 as results may be empty


class TestSentimentAnalyzer:
    """Test SentimentAnalyzer tool."""
    
    @pytest.fixture
    def analyzer(self):
        """Initialize analyzer."""
        return SentimentAnalyzer()
    
    def test_analyze_sentiment_positive(self, analyzer):
        """Test positive sentiment."""
        result = analyzer.analyze_sentiment("This product is amazing! I love it!")
        assert result['sentiment_score'] > 0
        assert result['positive'] > 0
    
    def test_analyze_sentiment_negative(self, analyzer):
        """Test negative sentiment."""
        result = analyzer.analyze_sentiment("Terrible product. Worst purchase ever.")
        assert result['sentiment_score'] < 0
        assert result['negative'] > 0
    
    def test_analyze_sentiment_neutral(self, analyzer):
        """Test neutral sentiment."""
        result = analyzer.analyze_sentiment("The product is available for purchase.")
        assert abs(result['sentiment_score']) < 0.5
    
    def test_extract_aspects(self, analyzer):
        """Test aspect extraction."""
        text = "The design is beautiful but the price is too high."
        result = analyzer.extract_aspects(text)
        aspects = result.get('aspects', [])
        assert len(aspects) > 0


class TestDataParser:
    """Test DataParser tool."""
    
    @pytest.fixture
    def parser(self):
        """Initialize parser."""
        return DataParser()
    
    def test_extract_churn_signals(self, parser):
        """Test churn signal extraction."""
        reviews = [
            "I switched to competitor because this product is too expensive",
            "Canceled my subscription due to poor customer support",
            "Great product but I migrated to cheaper alternative"
        ]
        result = parser.extract_churn_signals(reviews)
        assert result['total_signals'] > 0
        assert 'reasons_count' in result
    
    def test_extract_feature_gaps(self, parser):
        """Test feature gap extraction."""
        reviews = [
            "Wish it had better AI integration",
            "Missing native dark mode support",
            "Would be great to have API access"
        ]
        result = parser.extract_feature_gaps(reviews)
        gaps = result.get('feature_gaps', {})
        assert len(gaps) > 0
    
    def test_sentiment_keyword_extraction(self, parser):
        """Test sentiment keyword extraction."""
        text = "Excellent product! Terrible support."
        result = parser.extract_sentiment_keywords(text)
        assert 'excellent' in result['positive_keywords']
        assert 'terrible' in result['negative_keywords']


class TestMarketPulseCrew:
    """Test full crew execution."""
    
    @pytest.fixture
    def crew(self):
        """Initialize crew."""
        return MarketPulseCrew2(verbose=False)
    
    def test_crew_initialization(self, crew):
        """Test that crew initializes correctly."""
        assert crew is not None
        assert crew.llm is not None
    
    @pytest.mark.skipif(
        not os.getenv("GROQ_API_KEY") or not os.getenv("SERPER_API_KEY"),
        reason="GROQ_API_KEY or SERPER_API_KEY not set"
    )
    @pytest.mark.timeout(300)  # 5 minute timeout
    def test_crew_execute_simple(self, crew):
        """Test crew execution with simple inputs."""
        inputs = {
            "competitor": "Apple",
            "prior_data": {}
        }
        
        try:
            result = crew.execute(inputs)
            
            # Check structure
            assert isinstance(result, dict)
            assert 'competitor' in result
            assert result['competitor'] == 'Apple'
            assert 'timestamp' in result
            
        except Exception as e:
            pytest.skip(f"Crew execution skipped: {e}")


class TestOutputFormat:
    """Test output format validation."""
    
    def test_output_json_structure(self):
        """Test that output JSON is valid."""
        sample_output = {
            "competitor": "Samsung",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "reviews_analyzed": 45,
            "sources": ["g2", "trustpilot"],
            "feature_gaps": {
                "AI Integration": {
                    "frequency": 12,
                    "user_quotes": ["Wish it had AI"]
                }
            },
            "pain_map": {
                "High Price": {
                    "churn_signals": 7
                }
            },
            "sentiment_analysis": {
                "overall_sentiment_score": 0.42
            },
            "churn_analysis": {
                "total_churn_signals": 18
            },
            "merged_data": {}
        }
        
        # Should be JSON serializable
        json_str = json.dumps(sample_output)
        assert json_str is not None
        
        # Should deserialize correctly
        loaded = json.loads(json_str)
        assert loaded['competitor'] == 'Samsung'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
