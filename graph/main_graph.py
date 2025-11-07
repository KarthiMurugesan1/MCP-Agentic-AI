# MCP-Agentic-AI/graph/main_graph.py
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, Annotated, Sequence
import operator
import json
import re

# We will use LangChain's message types to store history
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage

# ---- Imports for reasoning, memory, and TOOLS ---- #
from reasoning.llm_reasoning import llm_reasoning_with_history
from tools.tool_registry import AVAILABLE_TOOLS, TOOL_DESCRIPTIONS

# --- FIXED ---
# We import the *actual* function from the LlamaIndex memory module
from memory.llama_index_memory import store_memory
# We no longer need get_embedding here, as store_memory handles it.
# --- END FIXED ---

# ---- 1. Define the State Schema ---- #
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]

# ---- 2. Define the Nodes ---- #

def call_planner_llm(state: AgentState):
    """
    This is the "brain." It looks at the conversation history and
    decides what to do next: call a tool or respond to the user.
    """
    print("🤖 [Node] Planner LLM is thinking...")
    messages = state['messages']
    
    system_prompt = f"""
You are JARVIS, a proactive and personalized AI assistant.
Your job is to fulfill the user's request, step-by-step.
You have access to the following tools:
{TOOL_DESCRIPTIONS}

**How to think (Your Re-planning Loop):**
1.  Look at the full conversation history.
2.  If the user just asked a question, formulate a plan (e.g., "I will try to open the file directly.")
3.  If your last tool call *failed* (e.g., "Error: Path not found"), you *must* re-plan.
4.  **RE-PLANNING LOGIC:**
    - If `open_path` fails: Your next step *must* be to use `find_file` to locate the file.
    - If `find_file` succeeds: Your next step *must* be to use `open_path` on the path returned by `find_file`.
    - If `find_file` fails: You must inform the user you could not find the file.
5.  If you have the final answer, respond directly as a string.
6.  If you need to use a tool, return *only* the JSON for that tool call.

**Tool Call JSON Format:**
{{
    "tool_name": "name_of_the_tool",
    "parameters": {{"arg_name": "arg_value"}}
}}

**Final Answer Format (if no tool is needed):**
"This is my final answer to the user."
"""
    
    llm_response = llm_reasoning_with_history(system_prompt, messages)
    
    try:
        match = re.search(r'\{.*\}', llm_response, re.DOTALL)
        if match:
            tool_call_json = json.loads(match.group())
            tool_name = tool_call_json.get("tool_name")
            parameters = tool_call_json.get("parameters", {})
            
            print(f"🤖 [Node] Planner wants to call tool: {tool_name}")
            new_ai_message = AIMessage(
                content="",
                tool_calls=[{
                    "id": f"tool_{len(messages)}",
                    "name": tool_name,
                    "args": parameters
                }]
            )
        else:
            print("🤖 [Node] Planner is responding directly.")
            new_ai_message = AIMessage(content=llm_response)
    
    except Exception as e:
        print(f"Error in planner: {e}. LLM response was: {llm_response}")
        new_ai_message = AIMessage(content="Sorry, I got confused. Please try again.")

    return {"messages": [new_ai_message]}


def call_tool_executor(state: AgentState):
    """
    This node executes the tool call requested by the planner LLM.
    """
    print("🤖 [Node] Tool Executor")
    last_message = state['messages'][-1]
    
    tool_call = last_message.tool_calls[0]
    tool_name = tool_call["name"]
    parameters = tool_call["args"]
    
    if tool_name in AVAILABLE_TOOLS:
        tool_function = AVAILABLE_TOOLS[tool_name]
        try:
            tool_result = tool_function(**parameters)
            tool_result_str = str(tool_result)
            print(f"🤖 [Node] Tool '{tool_name}' succeeded.")
        except Exception as e:
            tool_result_str = f"Error running tool: {e}"
            print(f"Error calling tool {tool_name}: {e}")
    else:
        tool_result_str = f"Error: Tool '{tool_name}' does not exist."

    return {"messages": [ToolMessage(content=tool_result_str, tool_call_id=tool_call["id"])]}


def respond_and_save_node(state: AgentState):
    """
    This node prints the final response and saves it to memory.
    It returns the final state, which the server will read.
    """
    final_response = state['messages'][-1].content
    print("🤖 JARVIS:", final_response) # The server will also log this
    
    # --- FIXED LOGIC ---
    # Find the *last* HumanMessage to get the most recent query
    user_query = ""
    for msg in reversed(state['messages']):
        if isinstance(msg, HumanMessage):
            user_query = msg.content
            break
            
    summary = f"User: \"{user_query}\" | JARVIS: \"{final_response}\""
    
    # LlamaIndex's `store_memory` handles embedding internally
    store_memory(summary)
    
    print(f"[STM] Stored: {summary}")
    
    return state

# ---- 3. Define the Graph Edges (The Router) ---- #

def should_continue(state: AgentState):
    """
    This is the "router" that creates the loop.
    """
    last_message = state['messages'][-1]
    
    if last_message.tool_calls:
        return "call_tool"
    else:
        return "end"

# ---- 4. Build the Graph ---- #
graph_builder = StateGraph(AgentState)

graph_builder.add_node("planner_llm", call_planner_llm)
graph_builder.add_node("tool_executor", call_tool_executor)
graph_builder.add_node("respond", respond_and_save_node)

graph_builder.set_entry_point("planner_llm")

graph_builder.add_conditional_edges(
    "planner_llm",
    should_continue,
    {
        "call_tool": "tool_executor",
        "end": "respond",
    },
)

graph_builder.add_edge("tool_executor", "planner_llm")
graph_builder.add_edge("respond", END)

memory = MemorySaver()
graph = graph_builder.compile(checkpointer=memory)