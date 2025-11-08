#!/usr/bin/env python3
"""
Script to initialize Ollama with a default model
"""
import requests
import time
import os

def pull_model(model_name="llama2"):
    """Pull a model into Ollama"""
    try:
        print(f"Pulling {model_name} model into Ollama...")
        
        # Ollama API endpoint for pulling models
        url = "http://localhost:11434/api/pull"
        
        # Payload for pulling the model
        payload = {
            "name": model_name
        }
        
        # Make the request
        response = requests.post(url, json=payload, stream=True)
        
        if response.status_code == 200:
            print(f"Successfully pulled {model_name} model!")
            return True
        else:
            print(f"Failed to pull model: {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"Error pulling model: {str(e)}")
        return False

def check_ollama_status():
    """Check if Ollama is running"""
    try:
        response = requests.get("http://localhost:11434/api/tags")
        return response.status_code == 200
    except:
        return False

def list_models():
    """List available models"""
    try:
        response = requests.get("http://localhost:11434/api/tags")
        if response.status_code == 200:
            data = response.json()
            print("Available models:")
            for model in data.get('models', []):
                print(f"  - {model['name']}")
            return True
        return False
    except Exception as e:
        print(f"Error listing models: {str(e)}")
        return False

if __name__ == "__main__":
    print("Initializing Ollama...")
    
    # Check if Ollama is running
    if not check_ollama_status():
        print("Ollama is not running. Please start Ollama first:")
        print("  ollama serve")
        exit(1)
    
    # List current models
    print("Current models:")
    list_models()
    
    # Pull default model if not present
    model_name = os.getenv("OLLAMA_MODEL", "llama2")
    
    print(f"\nPulling {model_name} model...")
    if pull_model(model_name):
        print("\nModel pull completed!")
        print("Current models after pull:")
        list_models()
    else:
        print("Failed to pull model. You may need to pull it manually:")
        print(f"  ollama pull {model_name}")