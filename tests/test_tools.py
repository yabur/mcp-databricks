#!/usr/bin/env python3
"""Test script to check if tools are registered."""
import json
import subprocess
import sys
import time

proc = subprocess.Popen(
    ["uv", "run", "python", "main.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    bufsize=1
)

print("Server started")
time.sleep(2)

# First initialize
init_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "test-client", "version": "1.0"}
    }
}

proc.stdin.write(json.dumps(init_request) + "\n")
proc.stdin.flush()
response1 = proc.stdout.readline()
print("Init response received")

# Now request tools list
tools_request = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
}

print("\nRequesting tools/list...")
proc.stdin.write(json.dumps(tools_request) + "\n")
proc.stdin.flush()

response2 = proc.stdout.readline()
print("Tools response:")
print(response2)

try:
    tools_obj = json.loads(response2)
    if "result" in tools_obj:
        tools = tools_obj["result"].get("tools", [])
        print(f"\nFound {len(tools)} tools:")
        for tool in tools:
            print(f"  - {tool['name']}: {tool.get('description', 'No description')}")
    elif "error" in tools_obj:
        print("Error:", tools_obj["error"])
except Exception as e:
    print("Failed to parse:", e)

proc.terminate()
proc.wait(timeout=5)
