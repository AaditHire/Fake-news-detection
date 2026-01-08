from datetime import datetime
from typing import Dict, Optional, List
import pandas as pd
from src.config.settings import Config

class TradingSignalGenerator:
    def __init__(self):
        self.fake_news_threshold = Config.FAKE_NEWS_THRESHOLD
        self.sentiment_threshold = Config.SENTIMENT_THRESHOLD
        
    def generate_signals(self, 
                        news_items: List[Dict], 
                        market_data: Optional[Dict] = None) -> List[Dict]:
        """Generate trading signals based on news analysis"""
        signals = []
        
        for news in news_items:
            signal = self._analyze_news_for_signal(news, market_data)
            if signal:
                signals.append(signal)
        
        return signals
    
    def _analyze_news_for_signal(self, 
                                news: Dict, 
                                market_data: Optional[Dict]) -> Optional[Dict]:
        """Analyze individual news item for trading signal"""
        
        # Check if news is likely fake
        if news.get('fake_probability', 0) > self.fake_news_threshold:
            return self._create_fake_news_signal(news)
        
        # Check sentiment for real news
        sentiment = news.get('sentiment_polarity', 0)
        if abs(sentiment) > self.sentiment_threshold:
            return self._create_sentiment_signal(news, sentiment)
        
        return None
    
    def _create_fake_news_signal(self, news: Dict) -> Dict:
        """Create trading signal for detected fake news"""
        return {
            'timestamp': datetime.now().isoformat(),
            'news_id': news.get('id'),
            'signal_type': 'FAKE_NEWS_DETECTED',
            'action': 'MONITOR',  # Be cautious with fake news
            'confidence': news.get('fake_probability', 0),
            'reason': f"Potential fake news detected: {news.get('title', '')[:50]}...",
            'risk_level': 'HIGH'
        }
    
    def _create_sentiment_signal(self, news: Dict, sentiment: float) -> Dict:
        """Create trading signal based on sentiment"""
        action = 'BUY' if sentiment > 0 else 'SELL'
        
        return {
            'timestamp': datetime.now().isoformat(),
            'news_id': news.get('id'),
            'signal_type': 'SENTIMENT_BASED',
            'action': action,
            'confidence': abs(sentiment),
            'reason': f"Strong {'positive' if sentiment > 0 else 'negative'} sentiment",
            'risk_level': 'MEDIUM' if news.get('credibility_score', 0) > 0.7 else 'HIGH'
        }