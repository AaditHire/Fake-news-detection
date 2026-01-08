# src/utils/helpers.py
import json
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
import hashlib
import re

def json_serializer(obj: Any) -> str:
    """Custom JSON serializer for datetime objects"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, timedelta):
        return str(obj)
    raise TypeError(f"Type {type(obj)} not serializable")

def safe_json_dumps(data: Any, indent: Optional[int] = None) -> str:
    """Safely convert data to JSON string"""
    return json.dumps(data, default=json_serializer, indent=indent)

def generate_hash(text: str, length: int = 16) -> str:
    """Generate a hash from text"""
    return hashlib.md5(text.encode()).hexdigest()[:length]

def extract_cryptocurrencies(text: str) -> List[str]:
    """Extract cryptocurrency mentions from text"""
    # Common cryptocurrency patterns
    crypto_patterns = [
        r'\bBTC\b',
        r'\bBitcoin\b',
        r'\bETH\b',
        r'\bEthereum\b',
        r'\bXRP\b',
        r'\bRipple\b',
        r'\bLTC\b',
        r'\bLitecoin\b',
        r'\bDOGE\b',
        r'\bDogecoin\b',
    ]
    
    found = []
    for pattern in crypto_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        found.extend([m.upper() for m in matches])
    
    return list(set(found))

def calculate_urgency_score(title: str, content: str) -> float:
    """
    Calculate urgency score based on keywords
    Higher score = more urgent/sensational
    """
    urgent_keywords = [
        'breaking', 'urgent', 'alert', 'warning', 'emergency',
        'critical', 'immediate', 'now', 'today', 'just in'
    ]
    
    sensational_keywords = [
        'crash', 'plunge', 'surge', 'explode', 'collapse',
        'moon', 'rocket', 'disaster', 'panic', 'fear'
    ]
    
    text = (title + ' ' + content).lower()
    
    score = 0.0
    
    # Check for urgent keywords
    for keyword in urgent_keywords:
        if keyword in text:
            score += 0.1
    
    # Check for sensational keywords
    for keyword in sensational_keywords:
        if keyword in text:
            score += 0.15
    
    # Check for exclamation marks and caps
    exclamation_count = text.count('!')
    score += min(exclamation_count * 0.05, 0.3)
    
    # Check for all caps words
    words = text.split()
    all_caps_words = sum(1 for word in words if word.isupper() and len(word) > 2)
    score += min(all_caps_words * 0.03, 0.2)
    
    return min(score, 1.0)

def validate_news_item(news_item: Dict) -> bool:
    """Validate a news item has required fields"""
    required_fields = ['id', 'title', 'published_at']
    
    for field in required_fields:
        if field not in news_item or not news_item[field]:
            return False
    
    return True

def format_timestamp(timestamp: str) -> str:
    """Format timestamp to readable format"""
    try:
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return timestamp