"""
Sentiment Analysis Engine using VADER
Handles social media text with emojis, hashtags, and slang
"""

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import re
from typing import Dict, List, Tuple


class SentimentAnalyzer:
    def __init__(self):
        self.analyzer = SentimentIntensityAnalyzer()

        # Common social media slang mappings
        self.slang_dict = {
            'lol': 'laugh out loud',
            'omg': 'oh my god',
            'btw': 'by the way',
            'imo': 'in my opinion',
            'imho': 'in my humble opinion',
            'tbh': 'to be honest',
            'smh': 'shaking my head',
            'fyi': 'for your information',
            'brb': 'be right back',
            'thx': 'thanks',
            'ty': 'thank you',
            'np': 'no problem',
            'idk': 'i do not know',
            'irl': 'in real life',
            'dm': 'direct message',
            'rt': 'retweet',
            'fomo': 'fear of missing out',
            'yolo': 'you only live once',
            'bae': 'before anyone else',
            'af': 'as fuck',
            'goat': 'greatest of all time',
            'lit': 'amazing',
            'salty': 'upset',
            'savage': 'brutal',
            'flex': 'show off',
            'stan': 'big fan'
        }

    def preprocess_text(self, text: str) -> str:
        """
        Preprocess social media text
        - Convert slang to full words
        - Handle hashtags
        - Preserve emojis (VADER handles them)
        """
        # Convert to lowercase for slang matching
        text_lower = text.lower()

        # Replace slang
        for slang, full_form in self.slang_dict.items():
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(slang) + r'\b'
            text_lower = re.sub(pattern, full_form, text_lower)

        # Remove hashtag symbol but keep the word
        text_lower = re.sub(r'#(\w+)', r'\1', text_lower)

        # Remove @mentions for cleaner analysis
        text_lower = re.sub(r'@\w+', '', text_lower)

        # Remove URLs
        text_lower = re.sub(r'http\S+|www.\S+', '', text_lower)

        # Remove extra whitespace
        text_lower = ' '.join(text_lower.split())

        return text_lower

    def analyze_sentiment(self, text: str) -> Dict:
        """
        Analyze sentiment of text using VADER
        Returns sentiment scores and classification
        """
        # Preprocess the text
        processed_text = self.preprocess_text(text)

        # Get VADER scores
        scores = self.analyzer.polarity_scores(processed_text)

        # Classify sentiment based on compound score
        compound = scores['compound']
        if compound >= 0.05:
            sentiment = 'Positive'
            emoji = '😊'
        elif compound <= -0.05:
            sentiment = 'Negative'
            emoji = '😞'
        else:
            sentiment = 'Neutral'
            emoji = '😐'

        return {
            'original_text': text,
            'processed_text': processed_text,
            'sentiment': sentiment,
            'emoji': emoji,
            'compound_score': round(compound, 4),
            'positive_score': round(scores['pos'], 4),
            'negative_score': round(scores['neg'], 4),
            'neutral_score': round(scores['neu'], 4),
            'confidence': self._calculate_confidence(compound)
        }

    def _calculate_confidence(self, compound: float) -> str:
        """
        Calculate confidence level based on compound score magnitude
        """
        abs_compound = abs(compound)
        if abs_compound >= 0.5:
            return 'High'
        elif abs_compound >= 0.2:
            return 'Medium'
        else:
            return 'Low'

    def batch_analyze(self, texts: List[str]) -> List[Dict]:
        """
        Analyze multiple texts and return results
        """
        results = []
        for text in texts:
            if text.strip():  # Skip empty texts
                result = self.analyze_sentiment(text)
                results.append(result)
        return results

    def get_statistics(self, results: List[Dict]) -> Dict:
        """
        Calculate statistics from batch analysis results
        """
        if not results:
            return {}

        total = len(results)
        positive = sum(1 for r in results if r['sentiment'] == 'Positive')
        negative = sum(1 for r in results if r['sentiment'] == 'Negative')
        neutral = sum(1 for r in results if r['sentiment'] == 'Neutral')

        avg_compound = sum(r['compound_score'] for r in results) / total

        return {
            'total_analyzed': total,
            'positive_count': positive,
            'negative_count': negative,
            'neutral_count': neutral,
            'positive_percentage': round((positive / total) * 100, 2),
            'negative_percentage': round((negative / total) * 100, 2),
            'neutral_percentage': round((neutral / total) * 100, 2),
            'average_compound_score': round(avg_compound, 4)
        }