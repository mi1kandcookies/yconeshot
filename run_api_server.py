#!/usr/bin/env python3
"""
Start the agent status API server for the dashboard.
Run this before starting the React dashboard.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.api_server import run_server

if __name__ == "__main__":
    print("="*60)
    print("Agent Status API Server")
    print("="*60)
    print("\nStarting server on http://localhost:5000")
    print("API endpoint: http://localhost:5000/api/status")
    print("\nPress Ctrl+C to stop")
    print("="*60)
    print()

    try:
        run_server(host='localhost', port=5000)
    except KeyboardInterrupt:
        print("\n\nShutting down server...")
        sys.exit(0)
