import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # CryptoPanic API
    CRYPTOPANIC_API_KEY = os.getenv("CRYPTOPANIC_API_KEY", "c2c1c17f8474899b2d07da605a737f179d2e70b1")
    CRYPTOPANIC_BASE_URL = "https://cryptopanic.com/api/developer/v2"
    
    # Model settings
    FAKE_NEWS_THRESHOLD = 0.7
    SENTIMENT_THRESHOLD = 0.3
    
    # Trading parameters
    MIN_VOLUME_REQUIREMENT = 1000000  # Minimum BTC volume for trading signal
    SIGNAL_DURATION_MINUTES = 5
    
    # Data collection
    COLLECTION_INTERVAL = 60  # seconds
    MAX_HISTORICAL_DAYS = 30