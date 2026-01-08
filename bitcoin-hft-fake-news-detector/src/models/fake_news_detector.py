import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib
from typing import Tuple, Dict
import pandas as pd

class FakeNewsDetector:
    def __init__(self, model_path: str = None):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.feature_names = []
        
        if model_path:
            self.load_model(model_path)
    
    def extract_features(self, news_data: pd.DataFrame) -> np.ndarray:
        """Extract features for fake news detection"""
        features = []
        
        for _, row in news_data.iterrows():
            feature_vector = [
                row.get('sentiment_polarity', 0),
                row.get('sentiment_subjectivity', 0),
                row.get('credibility_score', 0.5),
                row.get('vader_compound', 0),
                len(str(row.get('title', ''))),
                len(str(row.get('content', '')))
            ]
            features.append(feature_vector)
        
        return np.array(features)
    
    def predict(self, news_item: Dict) -> Tuple[bool, float]:
        """Predict if news is fake"""
        # Extract features
        features = self.extract_features(pd.DataFrame([news_item]))
        
        # Make prediction
        prediction = self.model.predict(features)[0]
        probability = self.model.predict_proba(features)[0][1]
        
        return bool(prediction), float(probability)
    
    def save_model(self, path: str):
        """Save model to disk"""
        joblib.dump({
            'model': self.model,
            'vectorizer': self.vectorizer,
            'features': self.feature_names
        }, path)
    
    def load_model(self, path: str):
        """Load model from disk"""
        data = joblib.load(path)
        self.model = data['model']
        self.vectorizer = data['vectorizer']
        self.feature_names = data['features']