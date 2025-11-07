# MCP-Agentic-AI/tools/tool_registry.py
import os
import subprocess

# --- 1. Define Your Tool Functions ---
# Add any Python functions you want your agent to use.

def list_files(directory: str = "."):
    """
    Lists all files and directories in a specified directory.
    Defaults to the current directory if none is provided.
    """
    if not os.path.exists(directory):
        return f"Error: Directory '{directory}' not found."
    try:
        files = os.listdir(directory)
        if not files:
            return f"The directory '{directory}' is empty."
        return f"Contents of '{directory}':\n" + "\n".join(files)
    except Exception as e:
        return f"Error listing files: {e}"

def read_file(file_path: str):
    """
    Reads the content of a specified file.
    """
    if not os.path.exists(file_path):
        return f"Error: File '{file_path}' not found."
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        return f"Content of '{file_path}':\n{content}"
    except Exception as e:
        return f"Error reading file: {e}"

# --- 2. Map Tool Names to Functions ---
# This dictionary tells the graph's "Tool Executor" which function to run.

AVAILABLE_TOOLS = {
    "list_files": list_files,
    "read_file": read_file,
    # Add more tools here, e.g.:
    # "run_shell_command": run_shell_command,
}

# --- 3. Create Tool Descriptions ---
# This string tells the "Planner" LLM how to use your tools.
# It MUST match the functions defined above.

TOOL_DESCRIPTIONS = """
- `list_files(directory: str = ".")`: Lists all files and directories in a specified directory. Defaults to the current directory if none is provided.
- `read_file(file_path: str)`: Reads the content of a specified file.
"""