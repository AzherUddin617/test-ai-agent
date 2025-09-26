# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a modular AI agent system with multiple backend options:

1. **gemini_server.py** - Flask-based REST API server for Google Gemini API (recommended - more powerful)
2. **gpt2_server.py** - Flask-based REST API server for local GPT-2 inference (offline option)
3. **local_agent.py** - Agent client with tool integration
4. **web_interface.py** - Web UI for the agent

## Architecture

### GPT-2 Server (gpt2_server.py)
- Wraps HuggingFace's GPT-2 models (gpt2, gpt2-medium, gpt2-large, gpt2-xl)
- Provides OpenAI-compatible API endpoints:
  - `/v1/chat/completions` - Chat-style completions
  - `/v1/completions` - Direct text completions
  - `/v1/models` - List available models
  - `/health` - Health check
- Uses Flask for HTTP server
- Supports CUDA/CPU inference
- Implements nucleus sampling (top_p) and temperature-based generation

### Local Agent (local_agent.py)
- Client that makes requests to the GPT-2 server
- Implements a simple rule-based tool selection system (since GPT-2 lacks native function calling)
- Available tools:
  - `web_search` - DuckDuckGo API integration
  - `calculate` - Safe math expression evaluation
  - `save_research` - Saves research to timestamped text files
  - `summarize_text` - Text summarization
- Maintains conversation history for context
- CLI-based interactive interface

## Running the System

### Option 1: Using Gemini (Recommended)

Get free API key: https://makersuite.google.com/app/apikey

```bash
# Terminal 1 - Start Gemini Server
set GEMINI_API_KEY=your_key
python gemini_server.py

# Terminal 2 - Start Web Interface
python web_interface.py

# Open browser: http://localhost:5000
```

### Option 2: Using Local GPT-2

```bash
# Terminal 1 - Start GPT-2 Server
python gpt2_server.py --model gpt2

# Terminal 2 - Start Web Interface or CLI
python web_interface.py
# or
python local_agent.py
```

## Dependencies

```bash
pip install flask google-generativeai transformers torch requests beautifulsoup4 pytz
```

Core dependencies:
- Flask - Web server (for all servers and web interface)
- google-generativeai - Gemini API client
- transformers, torch - For local GPT-2 (optional if using Gemini)
- requests, beautifulsoup4, pytz - For agent tools

## Code Conventions

- Python type hints used in local_agent.py
- Logging configured via Python's logging module in gpt2_server.py
- OpenAI API compatibility for easy integration with existing tools
- Error handling with try-except blocks and structured JSON error responses