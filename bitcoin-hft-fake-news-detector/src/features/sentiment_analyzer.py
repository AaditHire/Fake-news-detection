# src/features/sentiment_analyzer.py
import re
from textblob import TextBlob
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from typing import Dict, List  # ADD THIS IMPORT

class SentimentAnalyzer:
    def __init__(self):
        # Download NLTK data if not already present
        try:
            nltk.download('vader_lexicon', quiet=True)
        except:
            pass
        self.sia = SentimentIntensityAnalyzer()
        
    def analyze_sentiment(self, text: str) -> Dict:
        """Analyze sentiment of news text"""
        # Clean text
        cleaned_text = self._clean_text(text)
        
        # TextBlob sentiment
        blob = TextBlob(cleaned_text)
        polarity = blob.sentiment.polarity
        subjectivity = blob.sentiment.subjectivity
        
        # VADER sentiment
        vader_scores = self.sia.polarity_scores(cleaned_text)
        
        return {
            'polarity': polarity,
            'subjectivity': subjectivity,
            'vader_compound': vader_scores['compound'],
            'vader_pos': vader_scores['pos'],
            'vader_neg': vader_scores['neg'],
            'vader_neu': vader_scores['neu']
        }
    
    def analyze_with_context(self, title: str, content: str) -> Dict:
        """Analyze sentiment with context-aware processing"""
        # Clean but preserve important context
        cleaned_title = self._clean_text_preserve_context(title)
        cleaned_content = self._clean_text_preserve_context(content)
        
        combined_text = cleaned_title + ' ' + cleaned_content
        
        # TextBlob sentiment
        blob = TextBlob(combined_text)
        polarity = blob.sentiment.polarity
        subjectivity = blob.sentiment.subjectivity
        
        # VADER sentiment
        vader_scores = self.sia.polarity_scores(combined_text)
        
        # Context adjustment for crypto-specific terms
        context_adjustment = self._adjust_for_crypto_context(combined_text)
        adjusted_polarity = polarity + context_adjustment
        
        # Determine sentiment label
        sentiment_label = self._get_sentiment_label(adjusted_polarity)
        
        return {
            'polarity': adjusted_polarity,
            'subjectivity': subjectivity,
            'vader_compound': vader_scores['compound'],
            'vader_pos': vader_scores['pos'],
            'vader_neg': vader_scores['neg'],
            'vader_neu': vader_scores['neu'],
            'context_adjustment': context_adjustment,
            'sentiment_label': sentiment_label,
            'combined_text': combined_text[:200]  # For debugging
        }
    
    def _clean_text(self, text: str) -> str:
        """Clean and preprocess text"""
        if not text:
            return ""
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        # Remove special characters but keep spaces
        text = re.sub(r'[^\w\s]', '', text)
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text.lower()
    
    def _clean_text_preserve_context(self, text: str) -> str:
        """Clean text but preserve important financial context"""
        if not text:
            return ""
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        # Remove user mentions and hashtags
        text = re.sub(r'@\w+|#\w+', '', text)
        # Remove special characters except those important for sentiment
        text = re.sub(r'[^\w\s.!?$%&-]', '', text)
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text.lower()
    
    def _adjust_for_crypto_context(self, text: str) -> float:
        """Adjust sentiment based on crypto-specific context"""
        crypto_positive = [
            'bull', 'bullish', 'moon', 'rocket', 'surge', 'rally',
            'adoption', 'institutional', 'approved', 'green light',
            'breakout', 'resistance', 'support', 'accumulate',
            'growth', 'innovation', 'partnership', 'integration'
        ]
        
        crypto_negative = [
            'bear', 'bearish', 'dump', 'crash', 'plunge', 'collapse',
            'rejected', 'denied', 'fud', 'fear', 'selloff', 'liquidat',
            'warning', 'caution', 'risk', 'volatility', 'scam',
            'fraud', 'hack', 'exploit', 'regulation', 'ban'
        ]
        
        adjustment = 0.0
        text_lower = text.lower()
        
        for word in crypto_positive:
            if word in text_lower:
                adjustment += 0.03  # Smaller adjustment per word
        
        for word in crypto_negative:
            if word in text_lower:
                adjustment -= 0.03  # Smaller adjustment per word
        
        # Limit adjustment to reasonable range
        return max(-0.2, min(0.2, adjustment))
    
    def _get_sentiment_label(self, polarity: float) -> str:
        """Convert polarity to sentiment label"""
        if polarity > 0.3:
            return "STRONGLY POSITIVE"
        elif polarity > 0.15:
            return "POSITIVE"
        elif polarity > 0.05:
            return "SLIGHTLY POSITIVE"
        elif polarity > -0.05:
            return "NEUTRAL"
        elif polarity > -0.15:
            return "SLIGHTLY NEGATIVE"
        elif polarity > -0.3:
            return "NEGATIVE"
        else:
            return "STRONGLY NEGATIVE"
    
    def get_sentiment_emoji(self, polarity: float) -> str:
        """Get emoji representation of sentiment"""
        if polarity > 0.3:
            return "🚀"
        elif polarity > 0.15:
            return "📈"
        elif polarity > 0.05:
            return "↗️"
        elif polarity > -0.05:
            return "➡️"
        elif polarity > -0.15:
            return "↘️"
        elif polarity > -0.3:
            return "📉"
        else:
            return "💥"
    
    def analyze_batch(self, news_items: List[Dict]) -> List[Dict]:
        """Analyze sentiment for a batch of news items"""
        results = []
        
        for item in news_items:
            sentiment = self.analyze_with_context(
                item.get('title', ''),
                item.get('content', '')
            )
            
            results.append({
                'id': item.get('id'),
                'title': item.get('title'),
                'sentiment': sentiment,
                'emoji': self.get_sentiment_emoji(sentiment['polarity'])
            })
        
        return results
    
    def get_sentiment_summary(self, sentiment_results: List[Dict]) -> Dict:
        """Get summary statistics for sentiment analysis"""
        if not sentiment_results:
            return {}
        
        polarities = [r['sentiment']['polarity'] for r in sentiment_results]
        subjectivities = [r['sentiment']['subjectivity'] for r in sentiment_results]
        
        # Count by sentiment label
        label_counts = {}
        for result in sentiment_results:
            label = result['sentiment']['sentiment_label']
            label_counts[label] = label_counts.get(label, 0) + 1
        
        return {
            'average_polarity': sum(polarities) / len(polarities),
            'average_subjectivity': sum(subjectivities) / len(subjectivities),
            'max_polarity': max(polarities),
            'min_polarity': min(polarities),
            'label_distribution': label_counts,
            'total_items': len(sentiment_results),
            'overall_sentiment': self._get_sentiment_label(sum(polarities) / len(polarities))
        }