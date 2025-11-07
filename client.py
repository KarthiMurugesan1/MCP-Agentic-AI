# client.py
import requests
import json

SERVER_URL = "http://127.0.0.1:5000/chat"

# This ensures you use the same persistent memory thread
# You could also make this dynamic (e.g., ask the user for a session name)
SESSION_ID = "karthi_main_session" 

def run_ai_client(query):
    """
    Sends the query to the server and prints the response.
    """
    try:
        payload = {
            "query": query,
            "session_id": SESSION_ID
        }
        
        response = requests.post(SERVER_URL, json=payload)
        
        if response.status_code == 200:
            response_data = response.json()
            print("🤖 JARVIS:", response_data.get("response"))
        else:
            print(f"Error from server: {response.status_code} - {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the MCP server. Is server.py running?")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    print("🤖 [Client] Connected to MCP. Type 'exit' or 'quit' to stop.")
    
    while True:
        user_query = input("You: ")
        if user_query.lower() in ["exit", "quit"]:
            break
        
        run_ai_client(user_query)