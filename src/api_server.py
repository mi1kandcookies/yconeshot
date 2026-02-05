"""Simple API server to expose agent status to the dashboard"""
from flask import Flask, jsonify
from flask_cors import CORS
from src.status_tracker import tracker
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for React dashboard

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get current status of all agents"""
    return jsonify(tracker.get_status())

@app.route('/api/reset', methods=['POST'])
def reset_status():
    """Reset all agents to idle"""
    tracker.reset_all()
    return jsonify({"message": "Status reset"})

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy"})

def run_server(host='localhost', port=5000):
    """Run the API server"""
    print(f"Starting agent status API server on http://{host}:{port}")
    print(f"Dashboard can fetch status from http://{host}:{port}/api/status")
    app.run(host=host, port=port, debug=False)

if __name__ == "__main__":
    run_server()
