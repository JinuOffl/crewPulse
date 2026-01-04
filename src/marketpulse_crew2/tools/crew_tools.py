"""CrewAI-compatible tool wrappers for ReviewFetcher methods."""

from crewai import tool
from .review_fetcher import ReviewFetcher
from .sentiment_analyzer import SentimentAnalyzer
from .data_parser import DataParser
from .merger import DataMerger


class CrewTools:
    """Wraps raw methods as CrewAI @tool decorators."""
    
    def __init__(self):
        self.review_fetcher = ReviewFetcher()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.data_parser = DataParser()
        self.merger = DataMerger()
    
    @tool("Fetch G2 Reviews")
    def fetch_g2_reviews(self, competitor: str) -> str:
        """Fetch customer reviews from G2 for a competitor."""
        try:
            reviews = self.review_fetcher.fetch_g2_reviews(competitor, limit=10)
            return f"Found {len(reviews)} G2 reviews for {competitor}"
        except Exception as e:
            return f"Error fetching G2 reviews: {str(e)}"
    
    @tool("Fetch Trustpilot Reviews")
    def fetch_trustpilot_reviews(self, competitor: str) -> str:
        """Fetch customer reviews from Trustpilot for a competitor."""
        try:
            reviews = self.review_fetcher.fetch_trustpilot_reviews(competitor, limit=10)
            return f"Found {len(reviews)} Trustpilot reviews for {competitor}"
        except Exception as e:
            return f"Error fetching Trustpilot reviews: {str(e)}"
    
    @tool("Fetch Play Store Reviews")
    def fetch_play_store_reviews(self, competitor: str) -> str:
        """Fetch customer reviews from Google Play Store for a competitor."""
        try:
            reviews = self.review_fetcher.fetch_play_store_reviews(competitor, limit=10)
            return f"Found {len(reviews)} Play Store reviews for {competitor}"
        except Exception as e:
            return f"Error fetching Play Store reviews: {str(e)}"
    
    @tool("Fetch Web Reviews")
    def fetch_web_reviews(self, competitor: str) -> str:
        """Fetch customer reviews from web search results."""
        try:
            reviews = self.review_fetcher.fetch_web_reviews(competitor, limit=10)
            return f"Found {len(reviews)} web reviews for {competitor}"
        except Exception as e:
            return f"Error fetching web reviews: {str(e)}"
    
    @tool("Extract Churn Signals")
    def extract_churn_signals(self, reviews: str) -> str:
        """Extract churn signals from customer reviews."""
        try:
            signals = self.data_parser.extract_churn_signals(reviews)
            return f"Identified {len(signals)} churn signals"
        except Exception as e:
            return f"Error extracting churn signals: {str(e)}"
    
    @tool("Extract Feature Gaps")
    def extract_feature_gaps(self, reviews: str) -> str:
        """Extract missing features from customer reviews."""
        try:
            gaps = self.data_parser.extract_feature_gaps(reviews)
            return f"Identified {len(gaps)} feature gaps"
        except Exception as e:
            return f"Error extracting feature gaps: {str(e)}"
    
    @tool("Analyze Sentiment")
    def analyze_sentiment(self, text: str) -> str:
        """Analyze sentiment of customer feedback."""
        try:
            result = self.sentiment_analyzer.analyze_sentiment(text)
            return f"Sentiment analysis complete: {result}"
        except Exception as e:
            return f"Error analyzing sentiment: {str(e)}"
    
    @tool("Extract Aspects")
    def extract_aspects(self, text: str) -> str:
        """Extract aspect-based sentiment from text."""
        try:
            aspects = self.sentiment_analyzer.extract_aspects(text)
            return f"Extracted {len(aspects)} aspects"
        except Exception as e:
            return f"Error extracting aspects: {str(e)}"
    
    @tool("Merge Data")
    def merge_data(self, data: str) -> str:
        """Merge all analysis data into final output."""
        try:
            result = self.merger.merge_data(data)
            return "Data merged successfully"
        except Exception as e:
            return f"Error merging data: {str(e)}"
