from flask import Flask, render_template, request, jsonify, session
import secrets
from local_agent import LocalAIAgent
import os

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

agents = {}

def get_agent():
    if 'session_id' not in session:
        session['session_id'] = secrets.token_hex(16)

    session_id = session['session_id']
    if session_id not in agents:
        agents[session_id] = LocalAIAgent()

    return agents[session_id]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')

        if not user_message:
            return jsonify({'error': 'No message provided'}), 400

        agent = get_agent()
        response = agent.process_query(user_message)

        return jsonify({
            'response': response,
            'status': 'success'
        })

    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

@app.route('/api/clear', methods=['POST'])
def clear_history():
    try:
        session_id = session.get('session_id')
        if session_id and session_id in agents:
            agents[session_id].conversation_history = []

        return jsonify({
            'status': 'success',
            'message': 'Conversation history cleared'
        })

    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

if __name__ == '__main__':
    print("🌐 Starting Local AI Agent Web Interface...")
    print("📍 Open your browser and go to: http://localhost:5000")
    print("⚠️  Make sure GPT-2 server is running on http://127.0.0.1:8000")
    print("-" * 50)
    app.run(debug=True, port=5000)