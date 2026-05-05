Here is a comprehensive, production-ready README.md for your project. It covers the dual-folder architecture, environment setup, and execution steps using Astral's uv.

You can copy and paste this directly into a README.md file at the root of your project directory.

Markdown
# Agentic Web Researcher (MCP)

A modular, agentic AI application built using the **Model Context Protocol (MCP)**. This project demonstrates a decoupled architecture where a client AI Agent dynamically requests web search and web scraping capabilities from an independent MCP Data Server.

## 🏗 Architecture

This project is separated into two isolated microservices:

1. **`mcp-server`**: An independent Python application utilizing `FastMCP`. It registers and exposes secure functions (`web_search`, `web_scraper`) as tools. It has zero knowledge of LLMs.
2. **`mcp-client`**: The orchestration layer. It connects to the LLM (e.g., Azure OpenAI / OpenAI), establishes an MCP session with the server, and autonomously handles tool routing based on user prompts.

## 📁 Project Structure

```text
project-root/
├── mcp-client/
│   ├── .env               # Client-side API keys (LLM credentials)
│   ├── app.py             # The conversational loop and orchestration logic
│   └── pyproject.toml     # Client dependencies (openai, mcp, python-dotenv)
│
├── mcp-server/
│   ├── server.py          # FastMCP server exposing web tools
│   └── pyproject.toml     # Server dependencies (mcp, duckduckgo-search, beautifulsoup4)
│
└── README.md
⚙️ Prerequisites
Python 3.10+

uv (Extremely fast Python package installer and resolver)

An OpenAI or Azure OpenAI API Key

🚀 Setup & Installation
1. Configure the Client Environment
The client requires your LLM credentials to communicate with the model.

Navigate to the mcp-client folder.

Create a .env file:

Bash
cd mcp-client
touch .env

3. Add your LLM credentials to the `.env` file. 

**For OpenAI:**
```env
OPENAI_API_KEY=your_openai_api_key_here
For Azure OpenAI:

Code snippet
AZURE_OPENAI_API_KEY=your_azure_api_key_here
AZURE_OPENAI_ENDPOINT=[https://your-resource-name.openai.azure.com/](https://your-resource-name.openai.azure.com/)
AZURE_OPENAI_API_VERSION=2024-02-15-preview
(Ensure the MODEL variable in app.py is updated to your exact Azure Deployment Name if using Azure).

2. Install Dependencies
Because the projects are decoupled, they have distinct dependencies. Using uv, dependencies are handled automatically upon execution, but you can sync them manually if preferred:

Bash
# In mcp-client/
uv pip install -r requirements.txt # Or uv sync if using pyproject.toml

# In mcp-server/
uv pip install -r requirements.txt # Or uv sync if using pyproject.toml
💻 Running the Application
Local Execution (STDIO Transport)
The client is configured to automatically spawn the server as a background subprocess using its specific uv environment.

Open your terminal at the root folder (the parent of both mcp-client and mcp-server).

Run the client:

Bash
uv run mcp-client/app.py

3. Once connected, type your queries into the prompt!

### Testing the Server Standalone (MCP Inspector)
If you want to test the server's capabilities without running the AI client, you can use the official MCP Inspector web UI.

1. Run this command from the root directory:
   ```bash
   npx @modelcontextprotocol/inspector uv --directory mcp-server run server.py
   
Open the provided localhost link in your browser to manually execute the search and scrape tools.

🛠 Available Tools
web_search(query: str, max_results: int): Connects to DuckDuckGo to pull real-time internet search results.

web_scraper(url: str): Fetches a specified URL, strips away HTML/scripts, and returns the raw text content for the LLM to read and summarize.

🐛 Troubleshooting
Silent Crashes / Immediate Exit: Ensure your .env file is named correctly and placed specifically inside the mcp-client folder. Check that your LLM API keys are valid.

ModuleNotFoundError: Ensure you are running the app using uv run. The client script uses the --directory flag to ensure the server starts with the correct virtual environment.

Empty Tool Responses: Some websites use strict anti-bot measures (like Cloudflare) that block the beautifulsoup4 scraper. The agent is designed to handle this gracefully and will inform you if it cannot read a specific page.