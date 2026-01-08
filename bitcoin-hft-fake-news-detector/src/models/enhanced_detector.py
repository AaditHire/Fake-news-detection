# src/models/enhanced_detector.py
import numpy as np
from typing import Dict, Tuple, List  # ADD THIS IMPORT
import pandas as pd
import re

class EnhancedFakeNewsDetector:
    def __init__(self):
        # Weights for different factors
        self.weights = {
            'credibility': 0.35,
            'sentiment_extremity': 0.25,
            'subjectivity': 0.20,
            'urgency_keywords': 0.10,
            'source_reputation': 0.10
        }
        
        # Urgency/sensational keywords
        self.urgency_keywords = [
            'breaking', 'urgent', 'alert', 'warning', 'emergency',
            'critical', 'immediate', 'now', 'today', 'just in',
            'exclusive', 'shocking', 'unbelievable', 'amazing',
            'astounding', 'incredible', 'must see', 'viral'
        ]
        
        # Clickbait patterns
        self.clickbait_patterns = [
            r'you won\'t believe', r'this will blow your mind',
            r'what happened next', r'everyone is talking about',
            r'the secret to', r'they don\'t want you to know',
            r'this one trick', r'doctors hate this', r'bankers hate this'
        ]
        
        # Known unreliable domains (expand this list)
        self.unreliable_domains = [
            'bitcoinprofit.com', 'cryptoprofit.com', 'freebitcoin.com',
            'secretcrypto.com', 'instantprofit.com', 'cryptogetrich.com'
        ]
    
    def detect_fake_news(self, news_item: Dict, 
                        sentiment: Dict, 
                        credibility_score: float) -> Dict:
        """Comprehensive fake news detection"""
        
        # Calculate individual scores
        factors = {
            'credibility': self._score_credibility(credibility_score),
            'sentiment_extremity': self._score_sentiment_extremity(sentiment),
            'subjectivity': self._score_subjectivity(sentiment),
            'urgency_keywords': self._score_urgency_keywords(news_item),
            'source_reputation': self._score_source_reputation(news_item)
        }
        
        # Calculate weighted fake news probability
        fake_probability = sum(
            factors[factor] * self.weights[factor] 
            for factor in self.weights
        )
        
        # Get red flags
        red_flags = self._get_red_flags(news_item, sentiment, credibility_score)
        
        # Determine if fake (adjust threshold based on number of red flags)
        threshold = 0.7
        if len(red_flags) >= 3:
            threshold = 0.5
        elif len(red_flags) >= 2:
            threshold = 0.6
        
        is_fake = fake_probability > threshold or len(red_flags) >= 4
        
        return {
            'is_fake': is_fake,
            'fake_probability': fake_probability,
            'factors': {k: round(v, 3) for k, v in factors.items()},
            'red_flags': red_flags,
            'verdict': self._get_verdict(is_fake, fake_probability, red_flags),
            'threshold_used': threshold
        }
    
    def _score_credibility(self, credibility_score: float) -> float:
        """Convert credibility score to fake news probability"""
        return 1.0 - credibility_score  # Low credibility = high fake probability
    
    def _score_sentiment_extremity(self, sentiment: Dict) -> float:
        """Score sentiment extremity"""
        polarity = abs(sentiment.get('polarity', 0))
        vader_compound = abs(sentiment.get('vader_compound', 0))
        
        # Use the more extreme of the two
        extremity = max(polarity, vader_compound)
        
        if extremity > 0.8:
            return 0.9
        elif extremity > 0.6:
            return 0.7
        elif extremity > 0.4:
            return 0.5
        else:
            return 0.2
    
    def _score_subjectivity(self, sentiment: Dict) -> float:
        """Score subjectivity"""
        subjectivity = sentiment.get('subjectivity', 0)
        return min(subjectivity * 1.2, 1.0)  # Scale subjectivity
    
    def _score_urgency_keywords(self, news_item: Dict) -> float:
        """Score urgency/sensational keywords"""
        title = str(news_item.get('title', '')).lower()
        content = str(news_item.get('content', '')).lower()
        text = title + ' ' + content
        
        urgency_count = 0
        for keyword in self.urgency_keywords:
            if keyword in text:
                urgency_count += 1
        
        if urgency_count >= 4:
            return 0.9
        elif urgency_count >= 3:
            return 0.7
        elif urgency_count >= 2:
            return 0.5
        elif urgency_count >= 1:
            return 0.3
        else:
            return 0.1
    
    def _score_source_reputation(self, news_item: Dict) -> float:
        """Score source reputation"""
        domain = str(news_item.get('domain', '')).lower()
        source = str(news_item.get('source', '')).lower()
        
        # Check known unreliable domains
        if any(unreliable in domain for unreliable in self.unreliable_domains):
            return 0.9
        
        # Check source name for suspicious keywords
        suspicious_source_keywords = ['profit', 'free', 'secret', 'instant', 'getrich']
        if any(keyword in source for keyword in suspicious_source_keywords):
            return 0.7
        
        # Check for suspicious TLDs
        suspicious_tlds = ['.xyz', '.top', '.club', '.win', '.bid', '.guru']
        if any(domain.endswith(tld) for tld in suspicious_tlds):
            return 0.6
        
        return 0.2
    
    def _get_red_flags(self, news_item: Dict, 
                      sentiment: Dict, 
                      credibility_score: float) -> List[str]:
        """Get specific red flags"""
        red_flags = []
        
        title = str(news_item.get('title', '')).lower()
        content = str(news_item.get('content', '')).lower()
        
        # Check credibility
        if credibility_score < 0.3:
            red_flags.append(f"Very low credibility ({credibility_score:.2f})")
        elif credibility_score < 0.5:
            red_flags.append(f"Low credibility ({credibility_score:.2f})")
        
        # Check sentiment extremity
        if abs(sentiment.get('polarity', 0)) > 0.8:
            red_flags.append("Extreme sentiment (polarity > 0.8)")
        
        # Check subjectivity
        if sentiment.get('subjectivity', 0) > 0.9:
            red_flags.append("Highly subjective content (> 0.9)")
        
        # Check for clickbait patterns
        for pattern in self.clickbait_patterns:
            if re.search(pattern, title, re.IGNORECASE):
                red_flags.append("Clickbait title pattern")
                break
        
        # Check for excessive punctuation
        if title.count('!') > 2:
            red_flags.append(f"Excessive exclamation ({title.count('!')}!)")
        
        if title.count('?') > 3:
            red_flags.append(f"Many questions ({title.count('?')}?)")
        
        # Check for all caps
        words = title.split()
        all_caps_words = sum(1 for word in words if word.isupper() and len(word) > 2)
        if all_caps_words >= 3:
            red_flags.append(f"Multiple all-caps words ({all_caps_words})")
        
        # Check content length
        if len(content) < 50 and len(title) < 20:
            red_flags.append("Very short content")
        
        # Check for financial promises
        promise_patterns = [
            r'\b(100%|guaranteed|sure)\s+(profit|gain|win|success)\b',
            r'\bdouble your money\b',
            r'\bbecome a millionaire\b'
        ]
        
        for pattern in promise_patterns:
            if re.search(pattern, title + ' ' + content, re.IGNORECASE):
                red_flags.append("Financial promises/guarantees")
                break
        
        return red_flags
    
    def _get_verdict(self, is_fake: bool, 
                    probability: float, 
                    red_flags: List[str]) -> str:
        """Get human-readable verdict"""
        if is_fake:
            if probability > 0.85 or len(red_flags) >= 4:
                return "🚨 HIGH RISK: Very likely fake news"
            else:
                return "⚠️  MEDIUM RISK: Likely fake or heavily manipulated"
        else:
            if probability < 0.3 and len(red_flags) == 0:
                return "✅ LOW RISK: Appears legitimate"
            elif probability < 0.5:
                return "⚠️  MODERATE RISK: Some concerns but probably real"
            else:
                return "🔍 UNCLEAR: Needs further verification"