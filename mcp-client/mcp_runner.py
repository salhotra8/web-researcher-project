import os
import json
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import logging

load_dotenv()

AZURE_OPENAI_ENDPOINT = os.environ.get("MODEL_ENDPOINT")
SERVICE_LINE = os.environ.get("SERVICE_LINE")
BRAND = os.environ.get("BRAND")
API_VERSION = os.environ.get("api_version")
APIVERSION = os.environ.get("APIVERSION")

# Text Model Headers
CHAT_MODEL_NAME = os.environ.get("CHAT_MODEL_NAME")
SUBSCRIPTION_KEY = os.environ.get("AZURE_OPENAI_API_KEY")
PROJECT = os.environ.get("PROJECT")
DEPLOYMENT = os.environ.get("DEPLOYMENT")

dentsu_text_headers = {
    "x-service-line": SERVICE_LINE,
    "x-brand": BRAND,
    "x-project": PROJECT,
    "Content-Type": "application/json",
    "Cache-Control": "no-cache",
    "Ocp-Apim-Subscription-Key": SUBSCRIPTION_KEY,
    "api-version": APIVERSION,
}

llm = AsyncAzureOpenAI(
    api_version=API_VERSION,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,  # type: ignore
    api_key=SUBSCRIPTION_KEY,
    default_headers=dentsu_text_headers,
)


# === THE CONNECTION BRIDGE ===
# This is the ONLY place the client needs to know about the server.
# Update this path to point to exactly where your server.py lives on your machine.
current_dir = os.path.dirname(os.path.abspath(__file__))
SERVER_DIR = os.path.abspath(os.path.join(current_dir, "..", "mcp-server"))

# 2. Define the name of the script
SERVER_SCRIPT_NAME = "server.py"


async def run_agent():
    # Configure how the client will launch and connect to the separate server process
    server_params = StdioServerParameters(
        command="uv",
        args=[
            "--directory",
            SERVER_DIR,  # Forces uv to use the server's virtual environment
            "run",
            SERVER_SCRIPT_NAME,
        ],
    )

    print("Connecting to independent MCP Server...")

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("Connected! Server capabilities loaded.\n")

            # 1. Fetch remote tools
            tools_response = await session.list_tools()
            llm_tools = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.inputSchema,
                    },
                }
                for t in tools_response.tools
            ]

            # 2. Chat Loop
            messages = [{"role": "system", "content": "You are a helpful assistant."}]

            while True:
                try:
                    user_input = input("\nYou: ")
                    if user_input.lower() in ["exit", "quit"]:
                        break

                    messages.append({"role": "user", "content": user_input})

                    # Safely handle the API arguments
                    api_args = {
                        "model": CHAT_MODEL_NAME,
                        "messages": messages,
                    }
                    # Only attach tools if the server actually provided some
                    if len(llm_tools) > 0:
                        api_args["tools"] = llm_tools

                    # Make the call to the LLM
                    response = await llm.chat.completions.create(**api_args)

                    message = response.choices[0].message
                    messages.append(message)

                    # 3. Route remote tool execution
                    if message.tool_calls:
                        for tool_call in message.tool_calls:
                            print(
                                f"  -> Requesting server to execute: {tool_call.function.name}..."
                            )

                            tool_result = await session.call_tool(
                                tool_call.function.name,
                                arguments=json.loads(tool_call.function.arguments),
                            )

                            # Safely extract text
                            if tool_result.content and len(tool_result.content) > 0:
                                tool_text = tool_result.content[0].text
                            else:
                                tool_text = (
                                    "The tool executed, but returned an empty response."
                                )

                            # Safely check for server errors
                            if getattr(tool_result, "isError", False):
                                tool_text = (
                                    f"Tool execution failed. Server says: {tool_text}"
                                )

                            # Append this specific tool's result to the history
                            messages.append(
                                {
                                    "role": "tool",
                                    "tool_call_id": tool_call.id,
                                    "name": tool_call.function.name,
                                    "content": tool_text,
                                }
                            )

                        final_response = await llm.chat.completions.create(
                            model=CHAT_MODEL_NAME, messages=messages  # type: ignore
                        )
                        final_text = final_response.choices[0].message.content
                        messages.append({"role": "assistant", "content": final_text})  # type: ignore
                        print(f"\nAgent: {final_text}")
                    else:
                        print(f"\nAgent: {message.content}")

                # THIS CATCHES THE CRASH AND PRINTS IT
                except Exception as e:
                    print(f"\n[ERROR OCCURRED]: {str(e)}")
                    print(
                        "The app caught the error and kept the session alive. Try again or type 'quit'."
                    )
