
import requests

# Ollama's local API address
url = "http://localhost:11434/api/chat"

# Information we send to our AI model
data = {
    "model": "qwen2.5:3b",
    "messages": [
        {
            "role": "user",
            "content": "Explain what an AI agent is in simple English."
        }
    ],
    "stream": False
}

# Send the request to Ollama
response = requests.post(url, json=data, timeout=300)

# Check whether the request succeeded
response.raise_for_status()

# Extract the AI response
result = response.json()

print("\nAI RESPONSE:")
print(result["message"]["content"])
