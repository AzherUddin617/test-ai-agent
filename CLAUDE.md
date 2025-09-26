# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a local AI agent system built on GPT-2, consisting of:

1. **gpt2_server.py** - Flask-based REST API server providing OpenAI-compatible endpoints for local GPT-2 inference
2. **local_agent.py** - Agent client that consumes the GPT-2 API and provides tool integration (web search, calculations, file saving)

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

### Start the GPT-2 Server:
```bash
python gpt2_server.py --model gpt2 --host 127.0.0.1 --port 8000
```

Server options:
- `--model` - Model variant: gpt2, gpt2-medium, gpt2-large, gpt2-xl (default: gpt2)
- `--host` - Host to bind to (default: 127.0.0.1)
- `--port` - Port to bind to (default: 8000)
- `--max-length` - Max generation length (default: 512)
- `--temperature` - Sampling temperature (default: 0.7)
- `--top-p` - Nucleus sampling parameter (default: 0.9)

### Run the Agent Client:
```bash
python local_agent.py
```

The agent expects the GPT-2 server to be running at `http://127.0.0.1:8000`.

## Dependencies

This project requires:
- Flask - Web server
- transformers - HuggingFace models and tokenizers
- torch - PyTorch for model inference
- requests - HTTP client for agent

Note: No requirements.txt currently exists in this repository.

## Code Conventions

- Python type hints used in local_agent.py
- Logging configured via Python's logging module in gpt2_server.py
- OpenAI API compatibility for easy integration with existing tools
- Error handling with try-except blocks and structured JSON error responses