# server.py
from flask import Flask, request, jsonify
from graph.main_graph import graph  # Import your compiled graph
from langchain_core.messages import HumanMessage
import threading

app = Flask(__name__)

# A lock to ensure only one request is processed at a time per session
# This is a simple way to handle state in a stateful graph
session_locks = {}

@app.route("/chat", methods=["POST"])
def chat():
    """
    The main endpoint for the client to send queries to.
    """
    data = request.json
    query = data.get("query")
    
    # Use a persistent session ID, just like your original CONVERSATION_ID
    # Or you can have the client send one to manage multiple users
    conversation_id = data.get("session_id", "karthi_main_session")

    if not query:
        return jsonify({"error": "No query provided"}), 400

    print(f"🤖 [Server] Received query for session '{conversation_id}': {query}")

    # Get or create a lock for this specific conversation
    if conversation_id not in session_locks:
        session_locks[conversation_id] = threading.Lock()
    
    lock = session_locks[conversation_id]

    # Use the lock to prevent concurrent modifications to the same graph state
    with lock:
        try:
            # The "config" tells the graph which conversation thread to use
            config = {"configurable": {"thread_id": conversation_id}}
            
            # We "invoke" the graph with this new message
            # The graph will run all its steps (plan, tool, re-plan...)
            # until it hits the `respond_and_save_node`
            final_state = graph.invoke(
                {"messages": [HumanMessage(content=query)]},
                config=config
            )
            
            # Get the last message, which is JARVIS's final response
            final_response = final_state['messages'][-1].content
            print(f"🤖 [Server] Sending response: {final_response}")
            
            return jsonify({"response": final_response})

        except Exception as e:
            print(f"Error invoking graph: {e}")
            return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("🤖 [MCP Server] Online. (Loading graph and persistent memory...)")
    app.run(port=5000, debug=True) # Runs the server on http://localhost:5000