# src/features/credibility_scorer.py
import re
from typing import Dict, List
from urllib.parse import urlparse

class CredibilityScorer:
    def __init__(self):
        # Trusted domains with different weights
        self.trusted_domains = {
            'coindesk.com': 0.9,
            'cointelegraph.com': 0.85,
            'bloomberg.com': 0.95,
            'reuters.com': 0.96,
            'wsj.com': 0.94,
            'forbes.com': 0.88,
            'decrypt.co': 0.8,
            'theblock.co': 0.82,
            'cryptoslate.com': 0.75
        }
        
        # Suspicious patterns
        self.suspicious_patterns = [
            r'\b(100%|guaranteed|secret|instant|overnight)\s+(profit|gain|return|success)\b',
            r'\bfree\s+(money|crypto|bitcoin|eth)\b',
            r'\bnever\s+(seen|revealed|shared|told)\s+before\b',
            r'\b(this\s+will|going\s+to)\s+(moon|explode|rocket|surge)\b',
            r'\b(don\'t\s+miss|last\s+chance|limited\s+time)\b',
            r'\b(become\s+rich|get\s+rich|make\s+money)\s+(fast|quick|easy)\b'
        ]
        
        # Positive credibility indicators
        self.positive_indicators = [
            r'\b(analysis|research|report|study|data|according to)\b',
            r'\b(said|stated|reported|according|cited)\b',
            r'\b(source|sources|official|spokesperson)\b',
            r'\b(confirmed|verified|authenticated)\b'
        ]
    
    def calculate_credibility_score(self, news_item: Dict) -> float:
        """Calculate credibility score from 0 to 1"""
        score = 0.5  # Base neutral score
        
        # 1. Domain credibility (30% weight)
        domain_score = self._score_domain(news_item.get('domain', ''))
        score += domain_score * 0.3
        
        # 2. Content length and quality (20% weight)
        content_score = self._score_content_quality(news_item)
        score += content_score * 0.2
        
        # 3. Source attribution (20% weight)
        source_score = self._score_source_attribution(news_item)
        score += source_score * 0.2
        
        # 4. Suspicious pattern detection (negative 30% weight)
        suspicious_penalty = self._detect_suspicious_patterns(news_item)
        score -= suspicious_penalty * 0.3
        
        # Clamp between 0 and 1
        return max(0.0, min(1.0, score))
    
    def _score_domain(self, domain: str) -> float:
        """Score based on domain reputation"""
        domain_lower = domain.lower()
        
        # Check trusted domains
        for trusted_domain, trust_score in self.trusted_domains.items():
            if trusted_domain in domain_lower:
                return trust_score
        
        # Check for suspicious domains
        suspicious_keywords = ['free', 'profit', 'money', 'secret', 'bitcoinprofit']
        if any(keyword in domain_lower for keyword in suspicious_keywords):
            return 0.1
        
        # Generic news domains
        if any(ext in domain_lower for ext in ['.com', '.org', '.co', '.io']):
            return 0.6
        
        return 0.4
    
    def _score_content_quality(self, news_item: Dict) -> float:
        """Score based on content quality"""
        title = str(news_item.get('title', ''))
        content = str(news_item.get('content', ''))
        
        total_length = len(title) + len(content)
        
        # Length scoring
        if total_length > 500:
            length_score = 0.8
        elif total_length > 200:
            length_score = 0.6
        elif total_length > 50:
            length_score = 0.4
        else:
            length_score = 0.1
        
        # Structure scoring (presence of proper sentences)
        sentence_count = content.count('.') + content.count('!') + content.count('?')
        if sentence_count >= 3:
            structure_score = 0.8
        elif sentence_count >= 1:
            structure_score = 0.5
        else:
            structure_score = 0.2
        
        return (length_score + structure_score) / 2
    
    def _score_source_attribution(self, news_item: Dict) -> float:
        """Score based on source attribution"""
        content = str(news_item.get('content', '')).lower()
        title = str(news_item.get('title', '')).lower()
        full_text = title + ' ' + content
        
        # Check for positive indicators
        positive_count = 0
        for pattern in self.positive_indicators:
            if re.search(pattern, full_text):
                positive_count += 1
        
        if positive_count >= 3:
            return 0.9
        elif positive_count >= 2:
            return 0.7
        elif positive_count >= 1:
            return 0.5
        else:
            return 0.3
    
    def _detect_suspicious_patterns(self, news_item: Dict) -> float:
        """Detect suspicious patterns in content"""
        title = str(news_item.get('title', '')).lower()
        content = str(news_item.get('content', '')).lower()
        full_text = title + ' ' + content
        
        suspicious_count = 0
        for pattern in self.suspicious_patterns:
            if re.search(pattern, full_text):
                suspicious_count += 1
        
        # Calculate penalty
        if suspicious_count >= 3:
            return 0.9  # High penalty
        elif suspicious_count >= 2:
            return 0.6  # Medium penalty
        elif suspicious_count >= 1:
            return 0.3  # Low penalty
        else:
            return 0.0  # No penalty
    
    def get_credibility_assessment(self, score: float) -> Dict:
        """Get detailed assessment based on score"""
        if score >= 0.8:
            return {
                'level': 'HIGH',
                'emoji': '✅',
                'description': 'Very credible source',
                'action': 'Trust for trading decisions'
            }
        elif score >= 0.6:
            return {
                'level': 'MEDIUM_HIGH',
                'emoji': '👍',
                'description': 'Fairly credible',
                'action': 'Consider for trading'
            }
        elif score >= 0.4:
            return {
                'level': 'MEDIUM',
                'emoji': '⚠️',
                'description': 'Moderately credible',
                'action': 'Verify with other sources'
            }
        elif score >= 0.2:
            return {
                'level': 'LOW',
                'emoji': '🔍',
                'description': 'Low credibility',
                'action': 'Be cautious, likely biased'
            }
        else:
            return {
                'level': 'VERY_LOW',
                'emoji': '❌',
                'description': 'Very low credibility',
                'action': 'Ignore for trading, potential fake news'
            }