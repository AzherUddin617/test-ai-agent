import requests
from typing import List, Dict

class WebSearch:
    @staticmethod
    def web_search(query: str, num_results: int = 3) -> List[Dict]:
        try:
            url = f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1&skip_disambig=1"
            response = requests.get(url, timeout=10)
            data = response.json()

            results = []
            if data.get('RelatedTopics'):
                for topic in data['RelatedTopics'][:num_results]:
                    if isinstance(topic, dict) and 'Text' in topic:
                        results.append({
                            'title': topic.get('FirstURL', '').split('/')[-1],
                            'snippet': topic['Text'],
                            'url': topic.get('FirstURL', '')
                        })

            if not results and data.get('Abstract'):
                results.append({
                    'title': data.get('Heading', query),
                    'snippet': data['Abstract'],
                    'url': data.get('AbstractURL', '')
                })

            return results if results else [{'message': f'No results found for: {query}'}]
        except Exception as e:
            return [{'error': f"Search failed: {str(e)}"}]