# Local AI Agent System

A modular AI agent system with multiple tool integrations and support for both local GPT-2 and Google Gemini API.

## 🚀 Features

- **Multiple AI Backends**: Choose between local GPT-2 or cloud-based Gemini
- **8+ Tools**: File operations, code execution, weather, time utilities, text processing, web scraping, web search, calculator
- **Modular Design**: All tools organized in separate modules
- **Web Interface**: Beautiful gradient UI with example commands
- **OpenAI-Compatible API**: Easy integration

## 📦 Installation

```bash
pip install flask google-generativeai transformers torch requests beautifulsoup4 pytz
```

## 🔑 Getting Gemini API Key (Free)

1. Go to https://makersuite.google.com/app/apikey
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

## 🎯 Usage

### Option 1: Using Gemini (Recommended - More Powerful)

**Terminal 1 - Start Gemini Server:**
```bash
# Set API key as environment variable
set GEMINI_API_KEY=your_api_key_here

# Or pass directly
python gemini_server.py --api-key your_api_key_here
```

**Terminal 2 - Start Web Interface:**
```bash
python web_interface.py
```

**Open Browser:**
```
http://localhost:5000
```

### Option 2: Using Local GPT-2 (No API Key Required)

**Terminal 1 - Start GPT-2 Server:**
```bash
python gpt2_server.py --model gpt2
```

**Terminal 2 - Start Web Interface:**
```bash
python web_interface.py
```

### Option 3: Command Line Interface

```bash
# Start server (Gemini or GPT-2)
python gemini_server.py --api-key YOUR_KEY

# In another terminal
python local_agent.py
```

## 💡 Example Commands

### File Operations
- `list files in current directory`
- `read file test.txt`
- `write to file notes.txt with content: Hello World`

### Code Execution
- `run code: print("Hello World")`
- `execute code: for i in range(5): print(i)`

### Weather
- `what's the weather in London`
- `weather in Tokyo`

### Time & Date
- `what time is it`
- `current time in America/New_York`

### Text Processing
- `count words in: The quick brown fox`
- `analyze sentiment: This is amazing!`

### Web Search
- `search for Python tutorials`
- `find information about AI`

### Calculator
- `calculate 25 * 4 + 10`
- `what is 100 / 5`

## 📁 Project Structure

```
├── gemini_server.py        # Gemini API server (OpenAI compatible)
├── gpt2_server.py          # Local GPT-2 server
├── local_agent.py          # Main agent with tool integration
├── web_interface.py        # Flask web interface
├── tools/                  # Modular tool implementations
│   ├── file_ops.py
│   ├── code_executor.py
│   ├── weather.py
│   ├── time_utils.py
│   ├── text_processing.py
│   ├── web_scraper.py
│   └── web_search.py
├── templates/
│   └── index.html
└── static/
    ├── css/style.css
    └── js/script.js
```

## 🔧 Configuration

The agent connects to `http://127.0.0.1:8000` by default. Both servers use this port, so you can switch between them without changing the agent code.

## 📝 Notes

- **Gemini** is much more powerful and provides better responses
- **GPT-2** works offline but has limited capabilities
- Tool results are returned directly for best accuracy
- Web interface supports session-based conversation history

## 🆓 Free Tier Limits

**Gemini Free Tier:**
- 60 requests per minute
- 1500 requests per day
- Perfect for personal projects

## 🛠️ Development

To add new tools:
1. Create a new file in `tools/` directory
2. Implement your tool as a class with static methods
3. Import in `tools/__init__.py`
4. Add to agent's tools dictionary in `local_agent.py`
5. Add detection keywords in `analyze_query_for_tools()`

## 📄 License

MIT License - Feel free to use and modify!