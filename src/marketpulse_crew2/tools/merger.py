"""
Data Merger Tool - Merge Prior Crew Data with Customer Intelligence

Handles merging Crew 1 outputs with Crew 2 customer intelligence data.
Ensures mergeable format for downstream crews (Crew 3, etc.).
"""

import logging
import json
from typing import Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)


class DataMerger:
    """Merges crew outputs into unified intelligence."""
    
    def __init__(self):
        """Initialize merger."""
        pass
    
    def merge_data(
        self,
        prior_data: Dict[str, Any],
        customer_intel: Dict[str, Any],
        competitor: str
    ) -> Dict[str, Any]:
        """
        Merge prior crew data with customer intelligence.
        
        Structure:
        {
            "competitor": "...",
            "timestamp": "...",
            "merged_data": {
                "from_crew_1": {...},
                "crew_2_customer_intel": {...}
            }
        }
        """
        
        # Ensure base structure
        if not customer_intel:
            customer_intel = {}
        
        customer_intel['competitor'] = competitor
        customer_intel.setdefault('timestamp', datetime.utcnow().isoformat() + 'Z')
        
        # Add merge info
        merged = {
            'from_crew_1': prior_data if prior_data else {},
            'crew_2_additions': {
                'feature_gaps': customer_intel.get('feature_gaps', {}),
                'pain_map': customer_intel.get('pain_map', {}),
                'sentiment_analysis': customer_intel.get('sentiment_analysis', {}),
                'churn_analysis': customer_intel.get('churn_analysis', {}),
            }
        }
        
        customer_intel['merged_data'] = merged
        
        return customer_intel
    
    def validate_merged_structure(self, merged_data: Dict[str, Any]) -> bool:
        """Validate merged data structure."""
        required_fields = ['competitor', 'timestamp']
        
        for field in required_fields:
            if field not in merged_data:
                logger.warning(f"Missing required field: {field}")
                return False
        
        if 'merged_data' in merged_data:
            if 'from_crew_1' not in merged_data['merged_data']:
                logger.warning("Missing from_crew_1 in merged_data")
                return False
            if 'crew_2_additions' not in merged_data['merged_data']:
                logger.warning("Missing crew_2_additions in merged_data")
                return False
        
        return True
    
    def extract_key_insights(self, merged_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract key insights from merged data."""
        insights = {
            'competitor': merged_data.get('competitor'),
            'timestamp': merged_data.get('timestamp'),
        }
        
        # Feature gaps summary
        feature_gaps = merged_data.get('feature_gaps', {})
        if feature_gaps:
            top_gaps = sorted(
                feature_gaps.items(),
                key=lambda x: x[1].get('frequency', 0),
                reverse=True
            )[:5]
            insights['top_feature_gaps'] = [f[0] for f in top_gaps]
        
        # Pain map summary
        pain_map = merged_data.get('pain_map', {})
        if pain_map:
            top_pains = sorted(
                pain_map.items(),
                key=lambda x: x[1].get('churn_signals', 0),
                reverse=True
            )[:5]
            insights['top_pain_points'] = [p[0] for p in top_pains]
        
        # Sentiment summary
        sentiment = merged_data.get('sentiment_analysis', {})
        if sentiment:
            insights['overall_sentiment'] = sentiment.get('overall_sentiment_score')
        
        # Churn summary
        churn = merged_data.get('churn_analysis', {})
        if churn:
            insights['estimated_churn_rate'] = churn.get('estimated_churn_rate')
            insights['top_churn_reasons'] = churn.get('top_reasons', [])[:3]
        
        return insights
    
    def format_for_downstream(self, merged_data: Dict[str, Any]) -> str:
        """Format merged data for downstream crew consumption."""
        return json.dumps(merged_data, indent=2)
