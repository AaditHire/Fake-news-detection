# main.py
import sys
import os
import json
from datetime import datetime
import pandas as pd

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def print_header(title):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f" {title}")
    print("=" * 70)

def print_section(title):
    """Print section header"""
    print(f"\n{'━' * 40}")
    print(f" {title}")
    print(f"{'━' * 40}")

def main():
    print_header("BITCOIN HFT FAKE NEWS DETECTOR")
    print("Version: 2.0 | Enhanced Analysis System")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Import components
        from src.data.collector import CryptoPanicCollector
        from src.features.sentiment_analyzer import SentimentAnalyzer
        from src.features.credibility_scorer import CredibilityScorer
        from src.models.enhanced_detector import EnhancedFakeNewsDetector
        
        print_section("📡 INITIALIZING COMPONENTS")
        print("• Loading CryptoPanic Collector...")
        collector = CryptoPanicCollector()
        
        print("• Loading Sentiment Analyzer...")
        sentiment_analyzer = SentimentAnalyzer()
        
        print("• Loading Credibility Scorer...")
        credibility_scorer = CredibilityScorer()
        
        print("• Loading Enhanced Fake News Detector...")
        fake_news_detector = EnhancedFakeNewsDetector()
        
        print_section("📰 FETCHING BITCOIN NEWS")
        print("Connecting to CryptoPanic API...")
        raw_news = collector.fetch_news()
        
        if not raw_news:
            print("❌ ERROR: No news fetched. Check API connection and key.")
            return
        
        print(f"✅ SUCCESS: Fetched {len(raw_news)} Bitcoin news items")
        
        # Get news summary
        news_summary = collector.get_news_summary(raw_news)
        print(f"📊 News from {len(news_summary.get('sources', {}))} different sources")
        
        print_section("🔍 ANALYZING NEWS ITEMS")
        print("Processing and analyzing each news item...")
        
        # Initialize tracking variables
        analysis_results = []
        fake_news_count = 0
        suspicious_count = 0
        high_credibility_count = 0
        trading_signals = []
        
        # Analyze each news item (limit to 10 for display)
        display_limit = min(10, len(raw_news))
        
        for i, item in enumerate(raw_news[:display_limit]):
            print(f"\n📰 ITEM {i+1}/{display_limit}")
            print(f"   Title: {item.get('title', 'No title')[:80]}...")
            print(f"   Source: {item.get('source', 'Unknown')}")
            
            # 1. Analyze sentiment
            sentiment = sentiment_analyzer.analyze_with_context(
                item.get('title', ''),
                item.get('content', '')
            )
            
            # 2. Calculate credibility
            credibility = credibility_scorer.calculate_credibility_score(item)
            credibility_assessment = credibility_scorer.get_credibility_assessment(credibility)
            
            # 3. Detect fake news
            fake_news_detection = fake_news_detector.detect_fake_news(
                item, sentiment, credibility
            )
            
            # 4. Generate trading signal
            trading_signal = generate_trading_signal(item, sentiment, credibility, fake_news_detection)
            trading_signals.append(trading_signal)
            
            # Track counts
            if fake_news_detection['is_fake']:
                fake_news_count += 1
            if fake_news_detection['fake_probability'] > 0.5:
                suspicious_count += 1
            if credibility > 0.7:
                high_credibility_count += 1
            
            # Store results
            analysis_results.append({
                'id': item.get('id'),
                'title': item.get('title'),
                'source': item.get('source'),
                'sentiment': sentiment,
                'credibility': credibility,
                'credibility_assessment': credibility_assessment,
                'fake_news_detection': fake_news_detection,
                'trading_signal': trading_signal,
                'published_at': item.get('published_at'),
                'analysis_timestamp': datetime.now().isoformat()
            })
            
            # Display detailed analysis for first 3 items
            if i < 3:
                print(f"   Sentiment: {sentiment['sentiment_label']} {sentiment_analyzer.get_sentiment_emoji(sentiment['polarity'])}")
                print(f"   Credibility: {credibility_assessment['emoji']} {credibility_assessment['level']} ({credibility:.2f})")
                print(f"   Fake News Probability: {fake_news_detection['fake_probability']:.2f}")
                if fake_news_detection['red_flags']:
                    print(f"   🚨 Red Flags: {', '.join(fake_news_detection['red_flags'][:2])}")
        
        print_section("📊 ANALYSIS SUMMARY")
        
        # Calculate statistics
        total_analyzed = len(analysis_results)
        avg_credibility = sum(r['credibility'] for r in analysis_results) / total_analyzed if total_analyzed > 0 else 0
        avg_sentiment = sum(r['sentiment']['polarity'] for r in analysis_results) / total_analyzed if total_analyzed > 0 else 0
        
        # Display summary statistics
        print(f"📈 Total News Analyzed: {total_analyzed}")
        print(f"🎯 Average Credibility Score: {avg_credibility:.3f}")
        print(f"📊 Average Sentiment: {avg_sentiment:.3f}")
        print(f"🚨 Fake News Detected: {fake_news_count}")
        print(f"⚠️  Suspicious Items: {suspicious_count}")
        print(f"✅ High Credibility Items: {high_credibility_count}")
        
        # Sentiment distribution
        sentiment_labels = {}
        for result in analysis_results:
            label = result['sentiment']['sentiment_label']
            sentiment_labels[label] = sentiment_labels.get(label, 0) + 1
        
        print(f"\n🎭 Sentiment Distribution:")
        for label, count in sentiment_labels.items():
            percentage = (count / total_analyzed) * 100
            print(f"   {label}: {count} ({percentage:.1f}%)")
        
        print_section("💰 TRADING SIGNALS")
        
        # Analyze trading signals
        signal_counts = {}
        for signal in trading_signals:
            action = signal.get('action', 'HOLD')
            signal_counts[action] = signal_counts.get(action, 0) + 1
        
        print("Recommended Actions Based on Analysis:")
        for action, count in signal_counts.items():
            emoji = get_action_emoji(action)
            print(f"   {emoji} {action}: {count} signals")
        
        # Strongest signal
        if trading_signals:
            strongest_signal = max(trading_signals, key=lambda x: x.get('confidence', 0))
            print(f"\n🎯 STRONGEST SIGNAL:")
            print(f"   Action: {strongest_signal.get('action')}")
            print(f"   Confidence: {strongest_signal.get('confidence'):.2f}")
            print(f"   Reason: {strongest_signal.get('reason', 'N/A')}")
        
        print_section("💾 SAVING RESULTS")
        
        # Create data directory
        os.makedirs('data', exist_ok=True)
        os.makedirs('data/analysis', exist_ok=True)
        os.makedirs('data/raw', exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save analysis results
        results_file = f'data/analysis/analysis_{timestamp}.json'
        with open(results_file, 'w') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'summary': {
                    'total_news': total_analyzed,
                    'fake_news_count': fake_news_count,
                    'suspicious_count': suspicious_count,
                    'high_credibility_count': high_credibility_count,
                    'average_credibility': avg_credibility,
                    'average_sentiment': avg_sentiment
                },
                'analysis_results': analysis_results,
                'trading_signals': trading_signals
            }, f, indent=2, default=str)
        
        # Save raw news data
        raw_file = f'data/raw/news_{timestamp}.json'
        with open(raw_file, 'w') as f:
            json.dump([{
                'id': item.get('id'),
                'title': item.get('title'),
                'source': item.get('source'),
                'published_at': item.get('published_at'),
                'url': item.get('url')
            } for item in raw_news], f, indent=2, default=str)
        
        print(f"✅ Analysis saved to: {results_file}")
        print(f"✅ Raw data saved to: {raw_file}")
        
        print_section("🎯 RECOMMENDATIONS")
        
        # Generate recommendations
        if fake_news_count > total_analyzed * 0.3:
            print("⚠️  WARNING: High percentage of fake/suspicious news detected!")
            print("   Recommendation: Exercise extreme caution with trading decisions")
            print("   Consider: Waiting for more reliable news sources")
        elif avg_sentiment > 0.2:
            print("📈 Overall positive sentiment detected")
            print("   Recommendation: Consider bullish positions with proper risk management")
        elif avg_sentiment < -0.2:
            print("📉 Overall negative sentiment detected")
            print("   Recommendation: Consider bearish positions or risk-off strategy")
        else:
            print("⚖️  Neutral market sentiment")
            print("   Recommendation: Maintain current positions, monitor for changes")
        
        if avg_credibility < 0.5:
            print("\n🔍 Low average credibility score")
            print("   Recommendation: Verify news from multiple sources before acting")
        
        print(f"\n✨ Analysis completed at {datetime.now().strftime('%H:%M:%S')}")
        
    except ImportError as e:
        print(f"❌ IMPORT ERROR: {e}")
        print("\nMake sure all required packages are installed:")
        print("  pip install requests pandas nltk textblob scikit-learn")
        print("\nAnd all Python files are in the correct directories.")
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()

def generate_trading_signal(news_item, sentiment, credibility, fake_detection):
    """Generate trading signal based on analysis"""
    
    # Don't trade on fake news
    if fake_detection['is_fake']:
        return {
            'action': 'IGNORE',
            'confidence': 0.9,
            'reason': 'Fake news detected',
            'risk_level': 'HIGH'
        }
    
    # Adjust confidence based on credibility
    base_confidence = 0.5
    credibility_multiplier = credibility  # Higher credibility = more confidence
    
    polarity = sentiment['polarity']
    
    # Determine action based on sentiment
    if polarity > 0.3 and credibility > 0.6:
        action = 'BUY'
        confidence = base_confidence * credibility_multiplier * 1.5
        reason = 'Strong positive sentiment from credible source'
    elif polarity > 0.15 and credibility > 0.5:
        action = 'BUY_WEAK'
        confidence = base_confidence * credibility_multiplier * 1.2
        reason = 'Moderate positive sentiment'
    elif polarity < -0.3 and credibility > 0.6:
        action = 'SELL'
        confidence = base_confidence * credibility_multiplier * 1.5
        reason = 'Strong negative sentiment from credible source'
    elif polarity < -0.15 and credibility > 0.5:
        action = 'SELL_WEAK'
        confidence = base_confidence * credibility_multiplier * 1.2
        reason = 'Moderate negative sentiment'
    else:
        action = 'HOLD'
        confidence = base_confidence
        reason = 'Neutral sentiment or low credibility'
    
    # Adjust risk level
    if credibility > 0.7:
        risk_level = 'LOW'
    elif credibility > 0.5:
        risk_level = 'MEDIUM'
    else:
        risk_level = 'HIGH'
    
    return {
        'action': action,
        'confidence': min(confidence, 0.95),  # Cap at 0.95
        'reason': reason,
        'risk_level': risk_level,
        'sentiment_polarity': polarity,
        'credibility_score': credibility,
        'news_title': news_item.get('title', '')[:50]
    }

def get_action_emoji(action):
    """Get emoji for trading action"""
    emoji_map = {
        'BUY': '🟢',
        'BUY_WEAK': '🟡',
        'SELL': '🔴',
        'SELL_WEAK': '🟠',
        'HOLD': '⚪',
        'IGNORE': '🚫'
    }
    return emoji_map.get(action, '❓')

if __name__ == "__main__":
    main()