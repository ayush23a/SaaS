#!/usr/bin/env python3
"""
Test script to verify Ollama integration
"""
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_ollama_connection():
    """Test connection to Ollama"""
    ollama_url = os.getenv('OLLAMA_URL', 'http://localhost:11434/api/generate')
    model = os.getenv('OLLAMA_MODEL', 'llama2')
    
    print(f"Testing Ollama connection...")
    print(f"URL: {ollama_url}")
    print(f"Model: {model}")
    
    # Test if Ollama is running
    try:
        response = requests.get('http://localhost:11434/api/tags')
        if response.status_code == 200:
            print("✓ Ollama is running")
            data = response.json()
            print("Available models:")
            for model in data.get('models', []):
                print(f"  - {model['name']}")
        else:
            print(f"✗ Ollama is not responding properly: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Could not connect to Ollama: {e}")
        return False
    
    # Test a simple prompt
    try:
        print(f"\nTesting model generation...")
        payload = {
            "model": model,
            "prompt": "Say hello in one word",
            "stream": False,
            "options": {
                "temperature": 0.7,
                "max_tokens": 100
            }
        }
        
        response = requests.post(ollama_url, json=payload)
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Model response: {result.get('response', 'No response')}")
            return True
        else:
            print(f"✗ Model generation failed: {response.status_code}")
            print(response.text)
            return False
    except Exception as e:
        print(f"✗ Model test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_ollama_connection()
    if success:
        print("\n🎉 All tests passed! Ollama integration is working correctly.")
    else:
        print("\n❌ Tests failed. Please check your Ollama installation and configuration.")