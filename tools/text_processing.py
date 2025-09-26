import re
from collections import Counter

class TextProcessing:
    @staticmethod
    def extract_keywords(text: str, top_n: int = 10) -> str:
        try:
            words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())

            common_words = {'that', 'this', 'with', 'from', 'have', 'been', 'were', 'will',
                          'would', 'could', 'should', 'there', 'their', 'about', 'which', 'when'}
            filtered_words = [w for w in words if w not in common_words]

            word_freq = Counter(filtered_words)
            keywords = word_freq.most_common(top_n)

            if not keywords:
                return "No keywords found"

            result = f"Top {top_n} keywords:\n"
            for word, count in keywords:
                result += f"- {word}: {count} occurrence(s)\n"

            return result
        except Exception as e:
            return f"Error extracting keywords: {str(e)}"

    @staticmethod
    def count_words(text: str) -> str:
        try:
            words = text.split()
            chars = len(text)
            chars_no_spaces = len(text.replace(' ', ''))
            sentences = len(re.split(r'[.!?]+', text))
            lines = len(text.split('\n'))

            result = f"Text Statistics:\n"
            result += f"Words: {len(words)}\n"
            result += f"Characters: {chars}\n"
            result += f"Characters (no spaces): {chars_no_spaces}\n"
            result += f"Sentences: {sentences}\n"
            result += f"Lines: {lines}\n"

            return result
        except Exception as e:
            return f"Error counting words: {str(e)}"

    @staticmethod
    def sentiment_analysis(text: str) -> str:
        try:
            positive_words = {'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic',
                            'love', 'happy', 'best', 'awesome', 'perfect', 'beautiful'}
            negative_words = {'bad', 'terrible', 'awful', 'horrible', 'worst', 'hate', 'sad',
                            'poor', 'disappointing', 'difficult', 'problem', 'issue'}

            words = text.lower().split()
            positive_count = sum(1 for word in words if word in positive_words)
            negative_count = sum(1 for word in words if word in negative_words)

            total_sentiment_words = positive_count + negative_count
            if total_sentiment_words == 0:
                sentiment = "Neutral"
                score = 0
            else:
                score = (positive_count - negative_count) / total_sentiment_words
                if score > 0.3:
                    sentiment = "Positive"
                elif score < -0.3:
                    sentiment = "Negative"
                else:
                    sentiment = "Neutral"

            result = f"Sentiment Analysis:\n"
            result += f"Overall: {sentiment}\n"
            result += f"Score: {score:.2f}\n"
            result += f"Positive words: {positive_count}\n"
            result += f"Negative words: {negative_count}\n"

            return result
        except Exception as e:
            return f"Error analyzing sentiment: {str(e)}"