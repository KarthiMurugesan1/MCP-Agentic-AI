# perception/ollama_api.py
import requests
import json

# This is the default API endpoint for Ollama
OLLAMA_URL = "http://localhost:11434/v1/chat/completions"

# This is the model you are running (e.g., from `ollama run llama3:8b`)
MODEL_NAME = "llama3:8b" 

def ollama_reasoning(full_prompt: str):
    """
    Calls the local Ollama server for reasoning.
    Mimics the input/output of perplexity_search.
    """
    headers = {
        "Content-Type": "application/json"
    }

    # We send the entire formatted prompt as a single "user" message
    # This matches the structure of your llm_reasoning_with_history function
    data = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": full_prompt}
        ],
        "stream": False # We want the full response, not a stream
    }

    try:
        response = requests.post(OLLAMA_URL, json=data, headers=headers)
        response_json = response.json()
        
        # Extract the content, just like in perplexity_api.py
        return response_json["choices"][0]["message"]["content"]
    
    except requests.exceptions.ConnectionError:
        print("\n" + "="*50)
        print("ERROR: Could not connect to Ollama server.")
        print(f"Please ensure Ollama is running and serving '{MODEL_NAME}'.")
        print("You can start it by running: ollama run {MODEL_NAME}")
        print("="*50 + "\n")
        return "Error: Could not connect to local reasoning model."
    except Exception as e:
        print(f"Error calling Ollama: {e}")
        return f"Error from Ollama: {response.text}"