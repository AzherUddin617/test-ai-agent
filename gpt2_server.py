from flask import Flask, request, jsonify
from transformers import GPT2LMHeadModel, GPT2Tokenizer, pipeline
import torch
import json
import logging
from datetime import datetime
import argparse

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LocalGPT2API:
    def __init__(self, model_name="gpt2", max_length=512, temperature=0.7, top_p=0.9):
        """
        Initialize the GPT-2 model and tokenizer
        
        Args:
            model_name: GPT-2 model variant ("gpt2", "gpt2-medium", "gpt2-large", "gpt2-xl")
            max_length: Maximum tokens to generate
            temperature: Sampling temperature (0.1-1.0)
            top_p: Nucleus sampling parameter
        """
        self.model_name = model_name
        self.max_length = max_length
        self.temperature = temperature
        self.top_p = top_p
        
        logger.info(f"Loading {model_name} model...")
        
        # Load model and tokenizer
        self.tokenizer = GPT2Tokenizer.from_pretrained(model_name)
        self.model = GPT2LMHeadModel.from_pretrained(model_name)
        
        # Add padding token
        self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Check if CUDA is available
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        
        logger.info(f"Model loaded on {self.device}")
        
        # Create text generation pipeline
        self.generator = pipeline(
            'text-generation',
            model=self.model,
            tokenizer=self.tokenizer,
            device=0 if self.device == "cuda" else -1
        )
    
    def generate_text(self, prompt, max_tokens=None, temperature=None, top_p=None, stop_sequences=None):
        """
        Generate text using GPT-2
        
        Args:
            prompt: Input text prompt
            max_tokens: Maximum tokens to generate (overrides default)
            temperature: Sampling temperature (overrides default)
            top_p: Nucleus sampling (overrides default)
            stop_sequences: List of strings to stop generation
            
        Returns:
            Generated text
        """
        try:
            # Use provided parameters or defaults
            max_tokens = max_tokens or self.max_length
            temperature = temperature or self.temperature
            top_p = top_p or self.top_p
            
            # Generate text
            outputs = self.generator(
                prompt,
                max_length=len(self.tokenizer.encode(prompt)) + max_tokens,
                temperature=temperature,
                top_p=top_p,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                num_return_sequences=1,
                return_full_text=False
            )
            
            generated_text = outputs[0]['generated_text']
            
            # Apply stop sequences if provided
            if stop_sequences:
                for stop_seq in stop_sequences:
                    if stop_seq in generated_text:
                        generated_text = generated_text.split(stop_seq)[0]
                        break
            
            return generated_text.strip()
            
        except Exception as e:
            logger.error(f"Generation error: {str(e)}")
            return f"Error generating text: {str(e)}"
    
    def chat_completion(self, messages, max_tokens=150, temperature=None, top_p=None):
        """
        OpenAI-style chat completion
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            top_p: Nucleus sampling
            
        Returns:
            Chat completion response in OpenAI format
        """
        try:
            # Convert messages to a single prompt
            prompt = self._messages_to_prompt(messages)
            
            # Generate response
            response_text = self.generate_text(
                prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                stop_sequences=["\nHuman:", "\nUser:", "\nAssistant:"]
            )
            
            # Format response in OpenAI style
            return {
                "id": f"chatcmpl-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "object": "chat.completion",
                "created": int(datetime.now().timestamp()),
                "model": self.model_name,
                "choices": [{
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": response_text
                    },
                    "finish_reason": "stop"
                }],
                "usage": {
                    "prompt_tokens": len(self.tokenizer.encode(prompt)),
                    "completion_tokens": len(self.tokenizer.encode(response_text)),
                    "total_tokens": len(self.tokenizer.encode(prompt + response_text))
                }
            }
            
        except Exception as e:
            logger.error(f"Chat completion error: {str(e)}")
            return {
                "error": {
                    "message": str(e),
                    "type": "generation_error"
                }
            }
    
    def _messages_to_prompt(self, messages):
        """
        Convert OpenAI-style messages to a single prompt
        """
        prompt = ""
        for message in messages:
            role = message.get('role', 'user')
            content = message.get('content', '')
            
            if role == 'system':
                prompt += f"System: {content}\n\n"
            elif role == 'user':
                prompt += f"Human: {content}\n\n"
            elif role == 'assistant':
                prompt += f"Assistant: {content}\n\n"
        
        prompt += "Assistant:"
        return prompt

# Create Flask app
app = Flask(__name__)

# Global model instance
gpt2_api = None

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "model": gpt2_api.model_name if gpt2_api else "not loaded",
        "device": gpt2_api.device if gpt2_api else "unknown"
    })

@app.route('/v1/chat/completions', methods=['POST'])
def chat_completions():
    """
    OpenAI-compatible chat completions endpoint
    """
    try:
        data = request.get_json()
        
        # Extract parameters
        messages = data.get('messages', [])
        max_tokens = data.get('max_tokens', 150)
        temperature = data.get('temperature', 0.7)
        top_p = data.get('top_p', 0.9)
        
        if not messages:
            return jsonify({
                "error": {
                    "message": "Messages are required",
                    "type": "invalid_request_error"
                }
            }), 400
        
        # Generate response
        response = gpt2_api.chat_completion(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p
        )
        
        return jsonify(response)
        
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
    """
    OpenAI-compatible completions endpoint
    """
    try:
        data = request.get_json()
        
        # Extract parameters
        prompt = data.get('prompt', '')
        max_tokens = data.get('max_tokens', 150)
        temperature = data.get('temperature', 0.7)
        top_p = data.get('top_p', 0.9)
        stop = data.get('stop', None)
        
        if not prompt:
            return jsonify({
                "error": {
                    "message": "Prompt is required",
                    "type": "invalid_request_error"
                }
            }), 400
        
        # Generate response
        generated_text = gpt2_api.generate_text(
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            stop_sequences=stop if isinstance(stop, list) else [stop] if stop else None
        )
        
        response = {
            "id": f"cmpl-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "object": "text_completion",
            "created": int(datetime.now().timestamp()),
            "model": gpt2_api.model_name,
            "choices": [{
                "text": generated_text,
                "index": 0,
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": len(gpt2_api.tokenizer.encode(prompt)),
                "completion_tokens": len(gpt2_api.tokenizer.encode(generated_text)),
                "total_tokens": len(gpt2_api.tokenizer.encode(prompt + generated_text))
            }
        }
        
        return jsonify(response)
        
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
    """
    List available models
    """
    return jsonify({
        "object": "list",
        "data": [{
            "id": gpt2_api.model_name if gpt2_api else "gpt2",
            "object": "model",
            "created": int(datetime.now().timestamp()),
            "owned_by": "local"
        }]
    })

def main():
    parser = argparse.ArgumentParser(description='Local GPT-2 API Server')
    parser.add_argument('--model', default='gpt2', 
                       choices=['gpt2', 'gpt2-medium', 'gpt2-large', 'gpt2-xl'],
                       help='GPT-2 model variant to use')
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to')
    parser.add_argument('--port', type=int, default=8000, help='Port to bind to')
    parser.add_argument('--max-length', type=int, default=512, help='Maximum generation length')
    parser.add_argument('--temperature', type=float, default=0.7, help='Sampling temperature')
    parser.add_argument('--top-p', type=float, default=0.9, help='Nucleus sampling parameter')
    
    args = parser.parse_args()
    
    # Initialize the GPT-2 API
    global gpt2_api
    gpt2_api = LocalGPT2API(
        model_name=args.model,
        max_length=args.max_length,
        temperature=args.temperature,
        top_p=args.top_p
    )
    
    print(f"🤖 Starting Local GPT-2 API Server")
    print(f"Model: {args.model}")
    print(f"Device: {gpt2_api.device}")
    print(f"Server: http://{args.host}:{args.port}")
    print(f"Health check: http://{args.host}:{args.port}/health")
    print("-" * 50)
    
    # Start the Flask app
    app.run(host=args.host, port=args.port, debug=False)

if __name__ == '__main__':
    main()