#!/usr/bin/env python3
"""Test script to verify MCP server responds to initialization."""
import json
import subprocess
import sys
import time

# Start the server
proc = subprocess.Popen(
    ["uv", "run", "python", "main.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    bufsize=1
)

print("Server started with PID:", proc.pid)
time.sleep(2)

# Send MCP initialize message
init_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {
            "name": "test-client",
            "version": "1.0"
        }
    }
}

print("\nSending initialization request:")
print(json.dumps(init_request, indent=2))

try:
    proc.stdin.write(json.dumps(init_request) + "\n")
    proc.stdin.flush()
    print("\nWaiting for response...")
    
    # Read response
    response = proc.stdout.readline()
    print("\nServer response:")
    print(response)
    
    if response:
        try:
            resp_obj = json.loads(response)
            print("Parsed response:", json.dumps(resp_obj, indent=2))
        except json.JSONDecodeError as e:
            print("Failed to parse response:", e)
except Exception as e:
    print(f"Error: {e}")
finally:
    proc.terminate()
    proc.wait(timeout=5)
    print("\nServer terminated")
