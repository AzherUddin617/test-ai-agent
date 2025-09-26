from flask import Flask, request, jsonify
import google.generativeai as genai
import os
import logging
from datetime import datetime
import argparse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

gemini_model = None
api_key = None

def initialize_gemini(key):
    global gemini_model, api_key
    api_key = key
    genai.configure(api_key=api_key)

    # List available models to find the correct one
    try:
        models = genai.list_models()
        available = [m.name for m in models if 'generateContent' in m.supported_generation_methods]
        logger.info(f"Available models: {available}")

        # Try to use the first available model that supports generateContent
        if available:
            model_name = available[0].split('/')[-1]  # Extract model name
            gemini_model = genai.GenerativeModel(model_name)
            logger.info(f"Using model: {model_name}")
        else:
            # Fallback to common model names
            for name in ['gemini-1.5-pro', 'gemini-1.5-flash', 'gemini-pro']:
                try:
                    gemini_model = genai.GenerativeModel(name)
                    logger.info(f"Using model: {name}")
                    break
                except:
                    continue
    except Exception as e:
        logger.error(f"Error listing models: {e}")
        # Try the most common current model
        gemini_model = genai.GenerativeModel('gemini-1.5-pro')
        logger.info("Using fallback model: gemini-1.5-pro")

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "model": "gemini-pro",
        "provider": "Google Gemini"
    })

@app.route('/v1/chat/completions', methods=['POST'])
def chat_completions():
    try:
        data = request.get_json()

        messages = data.get('messages', [])
        max_tokens = data.get('max_tokens', 150)
        temperature = data.get('temperature', 0.7)

        if not messages:
            return jsonify({
                "error": {
                    "message": "Messages are required",
                    "type": "invalid_request_error"
                }
            }), 400

        prompt = convert_messages_to_prompt(messages)

        generation_config = genai.types.GenerationConfig(
            max_output_tokens=max_tokens,
            temperature=temperature,
        )

        response = gemini_model.generate_content(
            prompt,
            generation_config=generation_config
        )

        response_text = response.text if response.text else "No response generated"

        return jsonify({
            "id": f"chatcmpl-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "object": "chat.completion",
            "created": int(datetime.now().timestamp()),
            "model": "gemini-pro",
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": response_text
                },
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": len(prompt.split()),
                "completion_tokens": len(response_text.split()),
                "total_tokens": len(prompt.split()) + len(response_text.split())
            }
        })

    except Exception as e:
        logger.error(f"Chat completions error: {str(e)}")
        return jsonify({
            "error": {
                "message": str(e),
                "type": "internal_error"
            }
        }), 500

@app.route('/v1/completions', methods=['POST'])
def completions():
    try:
        data = request.get_json()

        prompt = data.get('prompt', '')
        max_tokens = data.get('max_tokens', 150)
        temperature = data.get('temperature', 0.7)

        if not prompt:
            return jsonify({
                "error": {
                    "message": "Prompt is required",
                    "type": "invalid_request_error"
                }
            }), 400

        generation_config = genai.types.GenerationConfig(
            max_output_tokens=max_tokens,
            temperature=temperature,
        )

        response = gemini_model.generate_content(
            prompt,
            generation_config=generation_config
        )

        generated_text = response.text if response.text else "No response generated"

        return jsonify({
            "id": f"cmpl-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "object": "text_completion",
            "created": int(datetime.now().timestamp()),
            "model": "gemini-pro",
            "choices": [{
                "text": generated_text,
                "index": 0,
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": len(prompt.split()),
                "completion_tokens": len(generated_text.split()),
                "total_tokens": len(prompt.split()) + len(generated_text.split())
            }
        })

    except Exception as e:
        logger.error(f"Completions error: {str(e)}")
        return jsonify({
            "error": {
                "message": str(e),
                "type": "internal_error"
            }
        }), 500

@app.route('/v1/models', methods=['GET'])
def list_models():
    return jsonify({
        "object": "list",
        "data": [{
            "id": "gemini-pro",
            "object": "model",
            "created": int(datetime.now().timestamp()),
            "owned_by": "google"
        }]
    })

def convert_messages_to_prompt(messages):
    prompt = ""
    for message in messages:
        role = message.get('role', 'user')
        content = message.get('content', '')

        if role == 'system':
            prompt += f"Instructions: {content}\n\n"
        elif role == 'user':
            prompt += f"User: {content}\n\n"
        elif role == 'assistant':
            prompt += f"Assistant: {content}\n\n"

    return prompt.strip()

def main():
    parser = argparse.ArgumentParser(description='Gemini API Server (OpenAI Compatible)')
    parser.add_argument('--api-key', help='Google Gemini API Key', required=False)
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to')
    parser.add_argument('--port', type=int, default=8000, help='Port to bind to')

    args = parser.parse_args()

    gemini_key = args.api_key or os.environ.get('GEMINI_API_KEY')

    if not gemini_key:
        print("❌ Error: Gemini API key not provided!")
        print("\nPlease provide your API key in one of these ways:")
        print("1. Command line: python gemini_server.py --api-key YOUR_KEY")
        print("2. Environment variable: set GEMINI_API_KEY=YOUR_KEY")
        print("\n📝 Get your free API key at: https://makersuite.google.com/app/apikey")
        return

    initialize_gemini(gemini_key)

    print(f"🤖 Starting Gemini API Server (OpenAI Compatible)")
    print(f"Model: gemini-pro")
    print(f"Server: http://{args.host}:{args.port}")
    print(f"Health check: http://{args.host}:{args.port}/health")
    print("-" * 50)

    app.run(host=args.host, port=args.port, debug=False)

if __name__ == '__main__':
    main()