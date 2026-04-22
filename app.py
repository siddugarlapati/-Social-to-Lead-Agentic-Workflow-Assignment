"""
Flask web server for the AutoStream AI Agent.

Provides a chat API and serves the web frontend.
"""

from flask import Flask, render_template, request, jsonify
import sys
import os
from pathlib import Path
from langchain_core.messages import AIMessage

sys.path.insert(0, str(Path(__file__).parent))

from agent.main import run_agent, create_initial_state

app = Flask(__name__)

# in-memory session storage (per session_id)
session_state = {}

WELCOME_MESSAGE = (
    "Hey! 👋 I'm the AutoStream assistant. "
    "We make AI-powered video editing tools for creators. "
    "Feel free to ask me anything — pricing, features, how to get started, whatever you need!"
)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/welcome', methods=['GET'])
def welcome():
    return jsonify({'message': WELCOME_MESSAGE})


@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message', '')
    session_id = data.get('session_id', 'default')

    # handle welcome trigger
    if user_message == '__welcome__':
        return jsonify({'response': WELCOME_MESSAGE, 'lead_captured': False})

    # get or create session state
    is_first_message = session_id not in session_state
    if session_id not in session_state:
        session_state[session_id] = create_initial_state()

    state = session_state[session_id]

    try:
        # run agent
        state = run_agent(user_message, state)
        session_state[session_id] = state

        # get last AI message
        messages = state.get('messages', [])
        ai_messages = [m for m in messages if isinstance(m, AIMessage)]
        response = ai_messages[-1].content if ai_messages else "Sorry, I didn't catch that."

        lead_captured = state.get('lead_captured', False)
        lead_info = None

        if lead_captured:
            lead_info = {
                'name': state.get('lead_name'),
                'email': state.get('lead_email'),
                'platform': state.get('lead_platform')
            }
            # reset for next conversation
            session_state[session_id] = create_initial_state()

        return jsonify({
            'response': response,
            'lead_captured': lead_captured,
            'lead_info': lead_info,
            'intent': state.get('intent'),
            'is_first': is_first_message
        })

    except Exception as e:
        print(f"[Chat Error] {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'response': "Sorry, something went wrong on my end. Please try again!",
            'lead_captured': False,
            'error': str(e)
        }), 500


@app.route('/api/reset', methods=['POST'])
def reset():
    data = request.json
    session_id = data.get('session_id', 'default')
    if session_id in session_state:
        del session_state[session_id]
    return jsonify({'status': 'reset'})


if __name__ == '__main__':
    app.run(debug=True, port=5001)