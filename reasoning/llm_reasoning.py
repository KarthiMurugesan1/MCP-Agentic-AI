# reasoning/llm_reasoning.py

# --- BEFORE ---
# from perception.perplexity_api import perplexity_search

# --- AFTER ---
# We import our new local model function instead
from perception.ollama_api import ollama_reasoning
# We still need perplexity for the *original* function (if you use it)
from perception.perplexity_api import perplexity_search


def llm_reasoning(query, context):
    """
    (Original function)
    ...
    """
    # This function remains unchanged and still uses Perplexity
    if context:
        prompt = f"Context: {context}\n\nUser Query: {query}"
    else:
        prompt = query
    response = perplexity_search(prompt)
    return response

# --- NEW FUNCTION for our Looping Agent ---
def llm_reasoning_with_history(system_prompt: str, history: list):
    """
    Generates a response using the LOCAL OLLAMA API with a full
    conversation history.
    """
    
    # ... (all the message formatting logic stays exactly the same) ...
    formatted_history = []
    for msg in history:
        if msg.type == "human":
            formatted_history.append(f"User: {msg.content}")
        elif msg.type == "ai":
            if msg.tool_calls:
                tool_call = msg.tool_calls[0]
                tool_name = tool_call['name']
                tool_args = tool_call['args']
                formatted_history.append(f"JARVIS: (Calling tool: {tool_name} with args: {tool_args})")
            else:
                formatted_history.append(f"JARVIS: {msg.content}")
        elif msg.type == "tool":
            formatted_history.append(f"Tool Result: {msg.content}")
            
    full_prompt = system_prompt + "\n\n**Conversation History:**\n" + "\n".join(formatted_history)
    full_prompt += "\n\nJARVIS: "
    
    # --- BEFORE ---
    # Call the Perplexity API
    # response = perplexity_search(full_prompt)
    
    # --- AFTER ---
    # Call the LOCAL Ollama API
    response = ollama_reasoning(full_prompt)
    
    return response.strip()