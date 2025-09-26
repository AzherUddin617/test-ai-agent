import requests
import json
from typing import List, Dict, Any
from datetime import datetime
import time
import re

from tools import (FileOperations, CodeExecutor, Weather, TimeUtils, TextProcessing,
                   WebScraper, WebSearch, FileSearch, MediaLibrary, DirectoryOpener, SubtitleTool)

class LocalAIAgent:
    def __init__(self, api_base_url: str = "http://127.0.0.1:8000", model_name: str = "gpt2"):
        """
        Initialize the AI Agent with local GPT-2 API
        
        Args:
            api_base_url: Base URL of your local GPT-2 API server
            model_name: Model name (matches what your server uses)
        """
        self.api_base_url = api_base_url.rstrip('/')
        self.model_name = model_name
        self.conversation_history = []
        self.file_ops = FileOperations()
        self.code_executor = CodeExecutor()
        self.weather = Weather()
        self.time_utils = TimeUtils()
        self.text_processing = TextProcessing()
        self.web_scraper = WebScraper()
        self.web_search_tool = WebSearch()
        self.file_search = FileSearch()
        self.media_library = MediaLibrary()
        self.directory_opener = DirectoryOpener()
        self.subtitle_tool = SubtitleTool()

        self.tools = {
            "web_search": self.web_search,
            "summarize": self.summarize_text,
            "save_research": self.save_research,
            "calculate": self.calculate,
            "file_read": self.file_ops.file_read,
            "file_write": self.file_ops.file_write,
            "file_append": self.file_ops.file_append,
            "list_files": self.file_ops.list_files,
            "execute_code": self.code_executor.execute_code,
            "get_weather": self.weather.get_weather,
            "get_time": self.time_utils.get_time,
            "convert_timezone": self.time_utils.convert_timezone,
            "set_timer": self.time_utils.set_timer,
            "extract_keywords": self.text_processing.extract_keywords,
            "count_words": self.text_processing.count_words,
            "sentiment_analysis": self.text_processing.sentiment_analysis,
            "scrape_webpage": self.web_scraper.scrape_webpage,
            "find_file": self.file_search.find_by_name,
            "search_by_extension": self.file_search.search_by_extension,
            "list_movies": self.media_library.list_movies,
            "list_series": self.media_library.list_series,
            "categorize_media": self.media_library.categorize_media,
            "recent_added": self.media_library.recent_added,
            "open_directory": self.directory_opener.open_directory,
            "open_file": self.directory_opener.open_with_default_app,
            "find_subtitles": self.subtitle_tool.find_subtitles,
            "list_videos_no_subs": self.subtitle_tool.list_videos_without_subtitles
        }
        
        # Test connection to local API
        self.test_connection()
    
    def test_connection(self):
        """Test connection to local API server"""
        try:
            response = requests.get(f"{self.api_base_url}/health", timeout=5)
            if response.status_code == 200:
                health_data = response.json()
                print(f"✅ Connected to local API: {health_data}")
            else:
                print(f"⚠️ API server responded with status {response.status_code}")
        except Exception as e:
            print(f"❌ Cannot connect to local API at {self.api_base_url}")
            print(f"Make sure your GPT-2 API server is running!")
            print(f"Error: {e}")
    
    def web_search(self, query: str, num_results: int = 3) -> List[Dict]:
        """
        Simple web search using DuckDuckGo API (free alternative)
        """
        try:
            # Using DuckDuckGo Instant Answer API (free)
            url = f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1&skip_disambig=1"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            results = []
            # Get related topics as search results
            if data.get('RelatedTopics'):
                for topic in data['RelatedTopics'][:num_results]:
                    if isinstance(topic, dict) and 'Text' in topic:
                        results.append({
                            'title': topic.get('FirstURL', '').split('/')[-1],
                            'snippet': topic['Text'],
                            'url': topic.get('FirstURL', '')
                        })
            
            # If no related topics, use abstract
            if not results and data.get('Abstract'):
                results.append({
                    'title': data.get('Heading', query),
                    'snippet': data['Abstract'],
                    'url': data.get('AbstractURL', '')
                })
            
            return results if results else [{'message': f'No results found for: {query}'}]
        except Exception as e:
            return [{'error': f"Search failed: {str(e)}"}]
    
    def calculate(self, expression: str) -> str:
        try:
            allowed_chars = set('0123456789+-*/.() ')
            if not all(c in allowed_chars for c in expression):
                return "Error: Invalid characters in expression"

            result = eval(expression)
            return f"{expression} = {result}"
        except Exception as e:
            return f"Error calculating {expression}: {str(e)}"

    def call_local_ai(self, messages: List[Dict], max_tokens: int = 150, temperature: float = 0.7) -> Dict:
        """
        Make API call to local GPT-2 server
        """
        headers = {
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': self.model_name,
            'messages': messages,
            'max_tokens': max_tokens,
            'temperature': temperature
        }
        
        try:
            response = requests.post(
                f'{self.api_base_url}/v1/chat/completions',
                headers=headers,
                json=payload,
                timeout=30
            )
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def summarize_text(self, text: str, max_length: int = 100) -> str:
        """
        Summarize text using local AI
        """
        messages = [
            {
                "role": "system",
                "content": f"Summarize the following text in {max_length} words or less. Be concise and capture key points."
            },
            {
                "role": "user",
                "content": f"Please summarize: {text}"
            }
        ]
        
        response = self.call_local_ai(messages, max_tokens=max_length)
        if 'choices' in response:
            return response['choices'][0]['message']['content']
        return f"Error: Could not summarize text - {response.get('error', 'Unknown error')}"
    
    def save_research(self, topic: str, content: str) -> str:
        """
        Save research to a file
        """
        try:
            filename = f"research_{topic.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"Research Topic: {topic}\n")
                f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("Generated by Local AI Agent\n")
                f.write("-" * 50 + "\n\n")
                f.write(content)
            return f"Research saved to {filename}"
        except Exception as e:
            return f"Error saving research: {str(e)}"
    
    def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """
        Execute a tool function
        """
        if tool_name in self.tools:
            return self.tools[tool_name](**kwargs)
        return f"Tool {tool_name} not found"
    
    def analyze_query_for_tools(self, query: str) -> List[str]:
        """
        Simple rule-based tool selection (since GPT-2 has limited function calling)
        """
        query_lower = query.lower()
        needed_tools = []
        
        # Check for search keywords
        search_keywords = ['search', 'find', 'research', 'look up', 'what is', 'who is', 'information about']
        if any(keyword in query_lower for keyword in search_keywords):
            needed_tools.append('web_search')
        
        # Check for calculation keywords
        calc_keywords = ['calculate', 'compute', 'math', '+', '-', '*', '/', '=']
        if any(keyword in query_lower for keyword in calc_keywords):
            needed_tools.append('calculate')
        
        # Check for save keywords
        save_keywords = ['save', 'store', 'remember']
        if any(keyword in query_lower for keyword in save_keywords):
            needed_tools.append('save_research')

        # Check for file operation keywords
        file_keywords = ['read file', 'open file', 'show file', 'file contents']
        if any(keyword in query_lower for keyword in file_keywords):
            needed_tools.append('file_read')

        write_keywords = ['write to file', 'create file', 'save to file']
        if any(keyword in query_lower for keyword in write_keywords):
            needed_tools.append('file_write')

        list_keywords = ['list files', 'show files', 'files in']
        if any(keyword in query_lower for keyword in list_keywords):
            needed_tools.append('list_files')

        code_keywords = ['run code', 'execute', 'run python', 'execute code']
        if any(keyword in query_lower for keyword in code_keywords):
            needed_tools.append('execute_code')

        weather_keywords = ['weather', 'forecast', 'climate']
        if any(keyword in query_lower for keyword in weather_keywords):
            needed_tools.append('get_weather')

        time_keywords = ['what time', 'current time', 'time now', 'time in']
        if any(keyword in query_lower for keyword in time_keywords):
            needed_tools.append('get_time')

        find_keywords = ['find file', 'search file', 'locate file', 'find by name']
        if any(keyword in query_lower for keyword in find_keywords):
            needed_tools.append('find_file')

        movie_keywords = ['list movies', 'show movies', 'all movies', 'movie list']
        if any(keyword in query_lower for keyword in movie_keywords):
            needed_tools.append('list_movies')

        series_keywords = ['list series', 'show series', 'tv shows', 'list tv']
        if any(keyword in query_lower for keyword in series_keywords):
            needed_tools.append('list_series')

        categorize_keywords = ['categorize media', 'organize media', 'media categories']
        if any(keyword in query_lower for keyword in categorize_keywords):
            needed_tools.append('categorize_media')

        recent_keywords = ['recent', 'recently added', 'new files', 'latest']
        if any(keyword in query_lower for keyword in recent_keywords):
            needed_tools.append('recent_added')

        open_keywords = ['open directory', 'open folder', 'show folder']
        if any(keyword in query_lower for keyword in open_keywords):
            needed_tools.append('open_directory')

        subtitle_keywords = ['find subtitle', 'subtitle for', 'srt file']
        if any(keyword in query_lower for keyword in subtitle_keywords):
            needed_tools.append('find_subtitles')

        nosub_keywords = ['no subtitle', 'missing subtitle', 'without subtitle']
        if any(keyword in query_lower for keyword in nosub_keywords):
            needed_tools.append('list_videos_no_subs')

        return needed_tools
    
    def extract_search_query(self, user_query: str) -> str:
        """
        Extract search query from user input
        """
        # Simple extraction - remove common prefixes
        query = user_query.lower()
        prefixes = ['search for', 'find', 'research', 'look up', 'what is', 'who is', 'tell me about']
        
        for prefix in prefixes:
            if query.startswith(prefix):
                return user_query[len(prefix):].strip()
        
        return user_query
    
    def process_query(self, user_query: str) -> str:
        """
        Main method to process user queries and decide what actions to take
        """
        print(f"🤔 Processing: {user_query}")
        
        # Analyze what tools might be needed
        needed_tools = self.analyze_query_for_tools(user_query)
        print(f"🔧 Detected tools needed: {needed_tools}")
        
        # Execute tools if needed
        tool_results = []

        if 'web_search' in needed_tools:
            search_query = self.extract_search_query(user_query)
            print(f"🔍 Searching for: {search_query}")
            search_results = self.web_search(search_query)
            tool_results.append(f"Search results for '{search_query}':\n" +
                              "\n".join([f"- {r.get('snippet', r)}" for r in search_results[:3]]))

        if 'calculate' in needed_tools:
            math_expressions = re.findall(r'[\d\+\-\*\/\.\(\)\s]+', user_query)
            for expr in math_expressions:
                if any(op in expr for op in ['+', '-', '*', '/']):
                    calc_result = self.calculate(expr.strip())
                    tool_results.append(f"Calculation: {calc_result}")

        if 'list_files' in needed_tools:
            print(f"📁 Listing files...")
            file_list = self.file_ops.list_files()
            tool_results.append(file_list)

        if 'file_read' in needed_tools:
            file_match = re.search(r'(?:file|read)\s+(.+?)(?:\s|$)', user_query, re.IGNORECASE)
            if file_match:
                filename = file_match.group(1).strip()
                print(f"📄 Reading file: {filename}")
                file_content = self.file_ops.file_read(filename)
                tool_results.append(file_content)

        if 'get_weather' in needed_tools:
            city_match = re.search(r'(?:weather|temperature|forecast)(?:\s+in\s+|\s+for\s+)?(.+?)(?:\?|$)', user_query, re.IGNORECASE)
            city = city_match.group(1).strip() if city_match else None
            print(f"🌤️ Getting weather for: {city if city else 'your location'}")
            weather_info = self.weather.get_weather(city=city)
            tool_results.append(weather_info)

        if 'get_time' in needed_tools:
            print(f"⏰ Getting current time...")
            time_info = self.time_utils.get_time()
            tool_results.append(time_info)

        if 'execute_code' in needed_tools:
            code_match = re.search(r'(?:code:|execute code:|run code:)\s*(.+)', user_query, re.IGNORECASE | re.DOTALL)
            if code_match:
                code = code_match.group(1).strip()
                print(f"💻 Executing code...")
                exec_result = self.code_executor.execute_code(code)
                tool_results.append(exec_result)

        if 'find_file' in needed_tools:
            search_match = re.search(r'(?:find|search|locate)\s+(?:file\s+)?(.+)', user_query, re.IGNORECASE)
            if search_match:
                search_term = search_match.group(1).strip()
                print(f"🔎 Searching for file: {search_term}")
                search_result = self.file_search.find_by_name(search_term, ".", True, 20)
                tool_results.append(search_result)

        if 'list_movies' in needed_tools:
            print(f"🎬 Listing movies...")
            movies = self.media_library.list_movies(".", "name")
            tool_results.append(movies)

        if 'list_series' in needed_tools:
            print(f"📺 Listing TV series...")
            series = self.media_library.list_series(".")
            tool_results.append(series)

        if 'categorize_media' in needed_tools:
            print(f"📊 Categorizing media...")
            categories = self.media_library.categorize_media(".")
            tool_results.append(categories)

        if 'recent_added' in needed_tools:
            print(f"🆕 Finding recently added files...")
            recent = self.media_library.recent_added(".", 7)
            tool_results.append(recent)

        if 'open_directory' in needed_tools:
            dir_match = re.search(r'(?:open|show)\s+(?:directory|folder)\s+(.+)', user_query, re.IGNORECASE)
            if dir_match:
                dir_path = dir_match.group(1).strip()
                print(f"📂 Opening directory: {dir_path}")
                open_result = self.directory_opener.open_directory(dir_path)
                tool_results.append(open_result)

        if 'find_subtitles' in needed_tools:
            video_match = re.search(r'(?:subtitle|srt)\s+(?:for\s+)?(.+)', user_query, re.IGNORECASE)
            if video_match:
                video_path = video_match.group(1).strip()
                print(f"📝 Finding subtitles for: {video_path}")
                subs = self.subtitle_tool.find_subtitles(video_path)
                tool_results.append(subs)

        if 'list_videos_no_subs' in needed_tools:
            print(f"🔍 Finding videos without subtitles...")
            no_subs = self.subtitle_tool.list_videos_without_subtitles(".")
            tool_results.append(no_subs)
        
        # If we have tool results, return them directly (GPT-2 is too small for proper responses)
        if tool_results:
            print("✅ Tool execution complete!")
            return "\n\n".join(tool_results)

        # Only use AI for conversational queries without tools
        context = ""
        system_prompt = """You are a helpful AI assistant. Keep responses short and direct."""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ]

        if self.conversation_history:
            messages = [{"role": "system", "content": system_prompt}] + \
                      self.conversation_history[-4:] + \
                      [{"role": "user", "content": user_query}]

        print("🤖 Generating response...")
        response = self.call_local_ai(messages, max_tokens=100, temperature=0.7)

        if 'error' in response:
            return f"Error: {response['error']}"

        ai_response = response['choices'][0]['message']['content']

        self.conversation_history.extend([
            {"role": "user", "content": user_query},
            {"role": "assistant", "content": ai_response}
        ])

        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]

        return ai_response

# Example usage
def main():
    print("🤖 Local AI Agent (Powered by GPT-2)")
    print("Make sure your GPT-2 API server is running on http://127.0.0.1:8000")
    print("Type 'quit' to exit")
    print("-" * 50)
    
    # Create the agent
    agent = LocalAIAgent()
    
    # Wait a moment for connection test
    time.sleep(1)
    
    while True:
        user_input = input("\nYou: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'bye']:
            print("Goodbye! 👋")
            break
        
        if not user_input:
            continue
        
        print()
        response = agent.process_query(user_input)
        print(f"🤖 Agent: {response}")

if __name__ == "__main__":
    main()