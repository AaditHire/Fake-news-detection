# src/data/collector.py
import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import time
import sys
import os
from urllib.parse import urlparse

# Add the src directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.config.settings import Config

# Simple logger if the proper one isn't available
try:
    from src.utils.logger import setup_logger
    logger = setup_logger(__name__)
except ImportError:
    import logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

class CryptoPanicCollector:
    def __init__(self):
        self.api_key = Config.CRYPTOPANIC_API_KEY
        self.base_url = Config.CRYPTOPANIC_BASE_URL
        logger.info(f"Initialized CryptoPanicCollector with API key: {self.api_key[:8]}...")
        
    def fetch_news(self, params: Optional[Dict] = None) -> List[Dict]:
        """Fetch news from CryptoPanic API"""
        default_params = {
            'auth_token': self.api_key,
            'kind': 'news',
            'public': 'true',
            'currencies': 'BTC'
        }
        
        if params:
            default_params.update(params)
        
        try:
            logger.info(f"Fetching news from CryptoPanic...")
            response = requests.get(
                f"{self.base_url}/posts/",
                params=default_params,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            # Process the results to extract better information
            processed_results = []
            for item in data.get('results', []):
                processed_item = self._process_news_item(item)
                processed_results.append(processed_item)
            
            logger.info(f"Successfully fetched {len(processed_results)} news items")
            return processed_results
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error fetching news: {e}")
            return []
        except Exception as e:
            logger.error(f"Error fetching news: {e}")
            return []
    
    def _process_news_item(self, item: Dict) -> Dict:
        """Process raw news item to extract useful information"""
        # Extract source information
        source_info = item.get('source', {})
        source_title = source_info.get('title', '')
        domain = item.get('domain', '')
        
        # If domain is empty but we have URL, extract domain from URL
        if not domain and item.get('url'):
            try:
                parsed_url = urlparse(item.get('url'))
                domain = parsed_url.netloc.replace('www.', '')
            except:
                pass
        
        # If source title is still empty, use domain
        if not source_title and domain:
            source_title = domain.split('.')[0].title() if '.' in domain else domain
        
        # Prepare content for analysis
        title = item.get('title', '')
        content = item.get('content', '') or title  # Use title if content is empty
        
        # Extract additional metadata
        currencies = item.get('currencies', [])
        currency_codes = [curr.get('code', '') for curr in currencies if curr.get('code')]
        
        return {
            'id': item.get('id'),
            'title': title,
            'content': content,
            'url': item.get('url'),
            'published_at': item.get('published_at'),
            'source': source_title if source_title else 'Unknown',
            'domain': domain if domain else 'Unknown',
            'kind': item.get('kind'),
            'votes': item.get('votes', {}),
            'currencies': currency_codes,
            'metadata': {
                'created_at': item.get('created_at'),
                'updated_at': item.get('updated_at'),
                'is_hot': item.get('is_hot', False),
                'is_project': item.get('is_project', False)
            }
        }
    
    def fetch_historical_news(self, days: int = 7) -> pd.DataFrame:
        """Fetch historical news for training"""
        all_news = []
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        logger.info(f"Fetching historical news from {start_date.date()} to {end_date.date()}")
        
        current_date = start_date
        while current_date < end_date:
            params = {
                'date': current_date.strftime('%Y-%m-%d'),
                'kind': 'news'
            }
            
            news_batch = self.fetch_news(params)
            all_news.extend(news_batch)
            
            current_date += timedelta(days=1)
            time.sleep(0.5)  # Rate limiting
            
        logger.info(f"Total historical news fetched: {len(all_news)}")
        return pd.DataFrame(all_news)
    
    def get_news_summary(self, news_items: List[Dict]) -> Dict:
        """Get summary statistics for news items"""
        if not news_items:
            return {}
        
        # Count by source
        sources = {}
        for item in news_items:
            source = item.get('source', 'Unknown')
            sources[source] = sources.get(source, 0) + 1
        
        # Count by sentiment trend (simple keyword-based)
        positive_keywords = ['bull', 'gain', 'rise', 'surge', 'rally', 'up']
        negative_keywords = ['bear', 'loss', 'fall', 'drop', 'crash', 'down']
        
        positive_count = 0
        negative_count = 0
        neutral_count = 0
        
        for item in news_items:
            title = item.get('title', '').lower()
            content = item.get('content', '').lower()
            text = title + ' ' + content
            
            has_positive = any(keyword in text for keyword in positive_keywords)
            has_negative = any(keyword in text for keyword in negative_keywords)
            
            if has_positive and not has_negative:
                positive_count += 1
            elif has_negative and not has_positive:
                negative_count += 1
            else:
                neutral_count += 1
        
        return {
            'total_items': len(news_items),
            'sources': sources,
            'sentiment_trend': {
                'positive': positive_count,
                'negative': negative_count,
                'neutral': neutral_count
            },
            'time_range': {
                'latest': news_items[0].get('published_at') if news_items else None,
                'oldest': news_items[-1].get('published_at') if news_items else None
            }
        }