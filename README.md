# AI Agent CLI

A powerful, multi-turn AI agent built with Python and the Google GenAI SDK. This agent can reason about tasks, execute local tools, and maintain conversation history to solve complex problems autonomously.

## Features

- **Multi-Turn Reasoning**: Orchestrates complex workflows by looping through multiple "thinking" and "action" phases.
- **Tool Integration**: Seamlessly executes local Python functions as tools (Function Calling).
- **Conversation State**: Maintains full message history, allowing the model to remember previous tool outputs and its own reasoning.
- **Configurable Constraints**: Limits execution to a maximum number of iterations to prevent infinite loops.
- **Verbose Logging**: Optional detailed output showing token usage and tool execution results.

## Built-In Tools

The agent comes equipped with a suite of file manipulation and execution tools:

- `get_files_info`: List files and directories within the working directory.
- `get_file_content`: Read the contents of a specific file.
- `write_file`: Create or overwrite files with new content.
- `run_python_file`: Execute Python scripts and capture their output.

## Tech Stack

- **Model**: `gemini-2.5-flash` via Google GenAI SDK.
- **Language**: Python 3.x
- **Environment**: Managed via `uv` or standard virtual environments.
- **Configuration**: `.env` for API keys and `config.py` for application constants.

## Setup

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd ai-agent
    ```

2.  **Install dependencies**:
    ```bash
    uv sync
    ```

3.  **Configure environment**:
    Create a `.env` file in the root directory and add your Google Gemini API key:
    ```env
    GEMINI_API_KEY=your_api_key_here
    ```

4.  **Set the working directory**:
    Update `WORKING_DIR` in `config.py` to the directory you want the agent to operate in (default is `./calculator`).

## Usage

Run the agent by providing a prompt:

```bash
python main.py "Analyze the files in the directory and fix any bugs in the calculator logic."
```

### Options

- `--verbose`: Enable detailed logging of token usage and tool results.

## Project Structure

- `main.py`: Entry point and agent loop orchestration.
- `call_function.py`: Dispatcher that maps AI "Work Orders" to Python functions.
- `functions/`: implementation of various tools available to the agent.
- `config.py`: Centralized configuration for timeouts, limits, and paths.
- `prompts.py`: System instructions defining the agent's persona and rules.
