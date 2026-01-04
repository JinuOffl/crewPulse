"""
Data Parser Tool - Structured Review Data Extraction

Parses raw review text to extract:
- Churn signals ("I left because...", "switched to...")
- Feature gaps ("wish it had...", "missing...")
- Sentiment keywords
- Citations and proof
"""

import logging
import re
from typing import Dict, List, Any, Tuple

logger = logging.getLogger(__name__)


class DataParser:
    """Parses review text into structured data."""
    
    # Patterns for churn signals
    CHURN_PATTERNS = [
        r'(?:canceled|switched|migrated|left|moved to|changed to|stopped using|no longer use|abandoned|discontinued)',
        r'(?:because|due to|reason:|since|after)\s+(.+?)(?:\.|,|$)',
        r'(?:I|we)\s+(?:cancelled|canceled|left|switched)\s+(?:to|for|because)\s+(.+?)(?:\.|,|$)',
    ]
    
    # Patterns for feature gaps
    FEATURE_PATTERNS = [
        r'wish it (?:had|has|would have)\s+(.+?)(?:\.|,|$)',
        r'(?:missing|lacking|no|doesn\'t have|doesn\'t include)\s+(.+?)(?:\.|,|$)',
        r'(?:should|would be great to)\s+(?:have|add|include|support)\s+(.+?)(?:\.|,|$)',
        r'(?:needs?|required?)\s+(.+?)(?:\.|,|$)',
        r'(?:unlike|unlike other).*?(?:which has|has)\s+(.+?)(?:\.|,|$)',
    ]
    
    # Patterns for sentiment keywords
    POSITIVE_KEYWORDS = {
        'excellent': 0.9, 'amazing': 0.9, 'love': 0.9, 'fantastic': 0.9,
        'great': 0.8, 'good': 0.7, 'very good': 0.8, 'best': 0.9,
        'easy': 0.7, 'simple': 0.7, 'intuitive': 0.8,
        'high quality': 0.8, 'reliable': 0.8, 'fast': 0.7,
        'professional': 0.7, 'smooth': 0.7, 'helpful': 0.7,
    }
    
    NEGATIVE_KEYWORDS = {
        'terrible': 0.9, 'awful': 0.9, 'hate': 0.9, 'horrible': 0.9,
        'bad': 0.8, 'poor': 0.8, 'worst': 0.9, 'useless': 0.9,
        'complicated': 0.7, 'confusing': 0.7, 'difficult': 0.6,
        'slow': 0.7, 'buggy': 0.8, 'crashes': 0.8,
        'expensive': 0.7, 'overpriced': 0.8, 'waste': 0.8,
    }
    
    def __init__(self):
        """Initialize parser."""
        self.churn_compiled = [re.compile(p, re.IGNORECASE) for p in self.CHURN_PATTERNS]
        self.feature_compiled = [re.compile(p, re.IGNORECASE) for p in self.FEATURE_PATTERNS]
    
    def extract_churn_signals(self, reviews: List[str]) -> Dict[str, Any]:
        """
        Extract churn signals from reviews.
        
        Returns:
        {
            'total_signals': N,
            'signals': [
                {
                    'quote': 'exact text',
                    'reason': 'categorized reason',
                    'confidence': 0.0-1.0
                }
            ]
        }
        """
        signals = []
        churn_reasons = {}
        
        for review in reviews:
            if not review:
                continue
            
            # Check for churn patterns
            for pattern in self.churn_compiled:
                matches = pattern.findall(review)
                for match in matches:
                    reason_text = match if isinstance(match, str) else str(match)
                    if reason_text:
                        category = self._categorize_churn_reason(reason_text)
                        
                        signal = {
                            'quote': review[:200],  # First 200 chars
                            'reason_text': reason_text[:100],
                            'reason_category': category,
                            'confidence': 0.8  # Pattern-based confidence
                        }
                        
                        signals.append(signal)
                        churn_reasons[category] = churn_reasons.get(category, 0) + 1
        
        return {
            'total_signals': len(signals),
            'reasons_count': churn_reasons,
            'signals': signals[:50]  # Limit to 50 signals
        }
    
    def extract_feature_gaps(self, reviews: List[str]) -> Dict[str, Any]:
        """
        Extract feature gap signals from reviews.
        
        Returns:
        {
            'feature_gaps': {
                'Feature Name': {
                    'frequency': N,
                    'quotes': ['quote1', 'quote2'],
                    'sentiment': 0.0-1.0
                }
            }
        }
        """
        feature_gaps = {}
        
        for review in reviews:
            if not review:
                continue
            
            # Check for feature patterns
            for pattern in self.feature_compiled:
                matches = pattern.findall(review)
                for match in matches:
                    feature = match if isinstance(match, str) else str(match)
                    feature = feature.strip()[:50]  # Clean and limit
                    
                    if feature and len(feature) > 3:  # Meaningful feature name
                        if feature not in feature_gaps:
                            feature_gaps[feature] = {
                                'frequency': 0,
                                'quotes': [],
                                'sentiment': -0.5  # Generally negative context
                            }
                        
                        feature_gaps[feature]['frequency'] += 1
                        if len(feature_gaps[feature]['quotes']) < 3:  # Limit examples
                            feature_gaps[feature]['quotes'].append(review[:100])
        
        return {'feature_gaps': feature_gaps}
    
    def extract_sentiment_keywords(self, text: str) -> Dict[str, Any]:
        """Extract sentiment keywords from text."""
        text_lower = text.lower()
        
        positive_found = {}
        negative_found = {}
        
        for keyword, score in self.POSITIVE_KEYWORDS.items():
            if keyword in text_lower:
                positive_found[keyword] = score
        
        for keyword, score in self.NEGATIVE_KEYWORDS.items():
            if keyword in text_lower:
                negative_found[keyword] = score
        
        return {
            'positive_keywords': positive_found,
            'negative_keywords': negative_found,
            'overall_sentiment': 'positive' if positive_found else ('negative' if negative_found else 'neutral')
        }
    
    def _categorize_churn_reason(self, reason_text: str) -> str:
        """Categorize churn reason into predefined categories."""
        reason_lower = reason_text.lower()
        
        categories = {
            'cost': ['price', 'expensive', 'cost', 'fee', 'cheap', 'cheaper', 'affordable'],
            'features': ['feature', 'functionality', 'capability', 'missing', 'lacking'],
            'support': ['support', 'customer service', 'help', 'slow response', 'no help'],
            'reliability': ['crash', 'bug', 'error', 'unstable', 'reliable', 'down'],
            'ease_of_use': ['complex', 'difficult', 'confusing', 'hard to use', 'intuitive'],
            'performance': ['slow', 'lag', 'fast', 'speed', 'performance'],
            'alternative': ['switched', 'moved to', 'using', 'competitor', 'alternative'],
            'user_experience': ['experience', 'interface', 'ui', 'ux', 'design'],
        }
        
        for category, keywords in categories.items():
            for keyword in keywords:
                if keyword in reason_lower:
                    return category
        
        return 'other'
    
    def parse_review_metadata(self, review: Dict[str, Any]) -> Dict[str, Any]:
        """Parse additional metadata from review."""
        text = review.get('review_text', '')
        
        parsed = {
            'original': review,
            'churn_signals': self.extract_churn_signals([text])['total_signals'] > 0,
            'feature_gaps': len(self.extract_feature_gaps([text]).get('feature_gaps', {})) > 0,
            'sentiment_keywords': self.extract_sentiment_keywords(text),
        }
        
        return parsed
