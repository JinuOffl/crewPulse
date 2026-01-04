"""
Sentiment Analyzer Tool - VADER + LLM-based Sentiment Analysis

Provides both fast VADER sentiment scoring and nuanced LLM-based analysis.
Extracts love signals (praised features) and hate signals (complained features).
"""

import logging
from typing import Dict, List, Any
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Analyzes sentiment from review text."""
    
    def __init__(self):
        """Initialize with VADER analyzer."""
        self.vader = SentimentIntensityAnalyzer()
        self._llm = None
    
    def _get_llm(self):
        """Lazy load LLM."""
        if self._llm is None:
            import os
            from dotenv import load_dotenv
            load_dotenv()
            
            groq_key = os.getenv("GROQ_API_KEY")
            if groq_key:
                from langchain_groq import ChatGroq
                self._llm = ChatGroq(
                    model_name="llama3-8b-8192",
                    temperature=0.3,
                    groq_api_key=groq_key
                )
            else:
                logger.warning("GROQ_API_KEY not set, LLM features disabled")
        
        return self._llm
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of text using VADER.
        
        Returns:
        {
            'sentiment_score': -1 to 1,
            'positive': 0-1,
            'negative': 0-1,
            'neutral': 0-1,
            'compound': -1 to 1
        }
        """
        if not text or not isinstance(text, str):
            return {
                'sentiment_score': 0.0,
                'positive': 0.0,
                'negative': 0.0,
                'neutral': 1.0,
                'compound': 0.0
            }
        
        try:
            scores = self.vader.polarity_scores(text)
            
            return {
                'sentiment_score': scores['compound'],  # Primary score: -1 to 1
                'positive': scores['pos'],
                'negative': scores['neg'],
                'neutral': scores['neu'],
                'compound': scores['compound']
            }
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return {
                'sentiment_score': 0.0,
                'positive': 0.0,
                'negative': 0.0,
                'neutral': 1.0,
                'compound': 0.0,
                'error': str(e)
            }
    
    def extract_aspects(self, text: str) -> Dict[str, Any]:
        """
        Extract product aspects and their sentiments.
        
        Looks for patterns like:
        - "The [aspect] is [sentiment adjective]"
        - "[Aspect] [sentiment verb]"
        """
        if not text:
            return {'aspects': []}
        
        try:
            # Aspect keywords mapping
            aspect_keywords = {
                'price': ['price', 'cost', 'expensive', 'cheap', 'value', 'fee'],
                'features': ['feature', 'functionality', 'capability', 'function'],
                'design': ['design', 'appearance', 'look', 'style', 'interface'],
                'support': ['support', 'customer service', 'help', 'assistance'],
                'quality': ['quality', 'build', 'durability', 'reliability'],
                'performance': ['performance', 'speed', 'fast', 'slow', 'lag'],
                'ease_of_use': ['easy', 'difficult', 'intuitive', 'user-friendly', 'complex']
            }
            
            text_lower = text.lower()
            aspects = []
            
            for aspect_name, keywords in aspect_keywords.items():
                for keyword in keywords:
                    if keyword in text_lower:
                        # Find sentence containing keyword
                        sentences = text.split('.')
                        for sent in sentences:
                            if keyword in sent.lower():
                                sentiment = self.analyze_sentiment(sent)
                                aspects.append({
                                    'aspect': aspect_name,
                                    'keyword': keyword,
                                    'sentence': sent.strip(),
                                    'sentiment': sentiment['sentiment_score']
                                })
                                break  # Only first mention per aspect per text
            
            return {'aspects': aspects}
        
        except Exception as e:
            logger.error(f"Aspect extraction failed: {e}")
            return {'aspects': [], 'error': str(e)}
    
    def get_love_signals(self, reviews: List[str]) -> Dict[str, Any]:
        """Extract love signals (praised features) from reviews."""
        love_signals = {}
        
        for review in reviews:
            aspects = self.extract_aspects(review)
            
            for aspect in aspects.get('aspects', []):
                if aspect['sentiment'] > 0.5:  # Strong positive
                    aspect_name = aspect['aspect']
                    if aspect_name not in love_signals:
                        love_signals[aspect_name] = {
                            'count': 0,
                            'avg_sentiment': 0,
                            'examples': []
                        }
                    
                    love_signals[aspect_name]['count'] += 1
                    love_signals[aspect_name]['avg_sentiment'] += aspect['sentiment']
                    love_signals[aspect_name]['examples'].append(aspect['sentence'][:100])
        
        # Calculate averages
        for signal in love_signals.values():
            if signal['count'] > 0:
                signal['avg_sentiment'] /= signal['count']
        
        return love_signals
    
    def get_hate_signals(self, reviews: List[str]) -> Dict[str, Any]:
        """Extract hate signals (complained features) from reviews."""
        hate_signals = {}
        
        for review in reviews:
            aspects = self.extract_aspects(review)
            
            for aspect in aspects.get('aspects', []):
                if aspect['sentiment'] < -0.5:  # Strong negative
                    aspect_name = aspect['aspect']
                    if aspect_name not in hate_signals:
                        hate_signals[aspect_name] = {
                            'count': 0,
                            'avg_sentiment': 0,
                            'examples': []
                        }
                    
                    hate_signals[aspect_name]['count'] += 1
                    hate_signals[aspect_name]['avg_sentiment'] += aspect['sentiment']
                    hate_signals[aspect_name]['examples'].append(aspect['sentence'][:100])
        
        # Calculate averages
        for signal in hate_signals.values():
            if signal['count'] > 0:
                signal['avg_sentiment'] /= signal['count']
        
        return hate_signals
    
    def overall_sentiment(self, reviews: List[str]) -> Dict[str, Any]:
        """Calculate overall sentiment across all reviews."""
        if not reviews:
            return {
                'overall_score': 0.0,
                'reviews_analyzed': 0,
                'distribution': {'positive': 0, 'neutral': 0, 'negative': 0}
            }
        
        scores = []
        distribution = {'positive': 0, 'neutral': 0, 'negative': 0}
        
        for review in reviews:
            sentiment = self.analyze_sentiment(review)
            score = sentiment['sentiment_score']
            scores.append(score)
            
            if score > 0.05:
                distribution['positive'] += 1
            elif score < -0.05:
                distribution['negative'] += 1
            else:
                distribution['neutral'] += 1
        
        avg_score = sum(scores) / len(scores) if scores else 0.0
        
        return {
            'overall_score': avg_score,
            'reviews_analyzed': len(reviews),
            'distribution': {
                'positive': distribution['positive'] / len(reviews) if reviews else 0,
                'neutral': distribution['neutral'] / len(reviews) if reviews else 0,
                'negative': distribution['negative'] / len(reviews) if reviews else 0,
            },
            'all_scores': scores
        }
