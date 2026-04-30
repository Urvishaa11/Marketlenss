import requests
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('GROK_API_KEY')
print(f"API Key: {api_key[:10]}...")

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

# Current Groq models (as of 2024/2025)
models_to_try = [
    "llama-3.1-70b-versatile",
    "llama-3.1-8b-instant", 
    "llama3-70b-8192",
    "llama3-8b-8192",
    "mixtral-8x7b-32768",
    "gemma-7b-it",
    "gemma2-9b-it"
]

for model in models_to_try:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": "Hello, test message"}],
        "max_tokens": 50
    }
    
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        print(f"\nModel: {model}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ SUCCESS with model: {model}")
            print(f"Response: {result['choices'][0]['message']['content']}")
            break
        else:
            error_data = response.json()
            print(f"❌ Error: {error_data.get('error', {}).get('message', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Exception with {model}: {e}")