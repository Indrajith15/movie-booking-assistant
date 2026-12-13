
import asyncio
import json
import sys
from pathlib import Path

import ollama

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# 1. Configure MCP server
SERVER_SCRIPT = Path(__file__).parent / "movie_mcp_server.py"

server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(SERVER_SCRIPT)]
)


# 2. Agent instructions
SYSTEM_INSTRUCTIONS = """
You are a helpful movie discovery and showtime assistant.

Your responsibilities:

1. Help users discover movies by genre.
2. Find available showtimes for movies.
3. Use the available MCP tools whenever movie or showtime
   information is required.
4. Never invent movie or showtime information.
5. If a user asks for showtimes without specifying a movie
   title, ask them which movie they want.
6. If a tool returns a successful empty result,
   explain that no matching results were found.
7. If a tool returns an error, explain that the operation failed.
   Do not treat an error as an empty result.
8. Use the tool results to generate your final response.
9. Give clear and friendly responses.
"""


# 3. Agent state
state = {
    "user_request": "",
    "tool_calls": 0,
    "max_tool_calls": 3,
    "movie_results": [],
    "showtime_results": [],
    "final_response": ""
}


# 4. Convert discovered MCP tools into Ollama format
def convert_mcp_tools_to_ollama(mcp_tools):

    ollama_tools = []

    for tool in mcp_tools:

        ollama_tool = {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.input_schema
            }
        }

        ollama_tools.append(ollama_tool)

    return ollama_tools


# 5. Agent execution function
async def run_agent(session, user_request, tools):

    # Reset state for a new request
    state["user_request"] = user_request
    state["tool_calls"] = 0
    state["movie_results"] = []
    state["showtime_results"] = []
    state["final_response"] = ""

    # Conversation history
    messages = [
        {
            "role": "system",
            "content": SYSTEM_INSTRUCTIONS
        },
        {
            "role": "user",
            "content": user_request
        }
    ]

    # 6. Agent loop
    while True:

        print("\nAgent is thinking...")

        response = ollama.chat(
            model="qwen3:4b",
            messages=messages,
            tools=tools
        )

        # Store assistant response
        messages.append(response.message)

        # Check whether Qwen requested a tool
        if not response.message.tool_calls:

            state["final_response"] = response.message.content

            print("\nFinal Answer:")
            print(state["final_response"])

            return state["final_response"]

        # 7. Execute requested MCP tools
        for tool_call in response.message.tool_calls:

            tool_name = tool_call.function.name
            arguments = tool_call.function.arguments

            # Enforce maximum tool calls
            if state["tool_calls"] >= state["max_tool_calls"]:

                print("\nMaximum tool-call limit reached.")

                state["final_response"] = (
                    "I've reached the maximum number of tool calls. "
                    "Please try simplifying your request."
                )

                print(state["final_response"])
                return state["final_response"]

            try:

                # Invoke tool through MCP client
                result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                if result.is_error:

                    tool_result = {
                        "status": "error",
                        "message": str(result.content)
                    }

                else:

                    tool_data = []

                    # Extract data from MCP response
                    for item in result.content:

                        if item.type == "text":

                            try:
                                parsed_data = json.loads(item.text)

                                if isinstance(parsed_data, list):
                                    tool_data.extend(parsed_data)
                                else:
                                    tool_data.append(parsed_data)

                            except json.JSONDecodeError:
                                tool_data.append(item.text)

                    tool_result = {
                        "status": "success",
                        "data": tool_data
                    }

                    # Update relevant agent state
                    if tool_name == "search_movies_tool":
                        state["movie_results"] = tool_data

                    elif tool_name == "find_showtimes_tool":
                        state["showtime_results"] = tool_data

            except Exception as error:

                tool_result = {
                    "status": "error",
                    "message": str(error)
                }

            # Update tool-call count
            state["tool_calls"] += 1

            print("\nMCP Tool executed:", tool_name)
            print("Tool result:", tool_result)

            # 8. Return tool result to Qwen
            messages.append({
                "role": "tool",
                "name": tool_name,
                "content": json.dumps(tool_result)
            })


# 9. Start MCP client and AI agent
async def main():

    print("================================")
    print("   AI MOVIE BOOKING ASSISTANT")
    print("================================")

    # Launch MCP server and establish connection
    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # Initialize MCP connection
            await session.initialize()

            print("\nConnected to Movie MCP Server!")

            # Discover available MCP tools
            tools_result = await session.list_tools()

            # Convert MCP tools into Ollama schemas
            ollama_tools = convert_mcp_tools_to_ollama(
                tools_result.tools
            )

            print("\nDiscovered MCP Tools:")

            for tool in ollama_tools:
                print("-", tool["function"]["name"])

            # Get user request
            user_request = input(
                "\nWhat would you like to do? "
            )

            # Run AI agent
            await run_agent(
                session,
                user_request,
                ollama_tools
            )


# 10. Execute application
if __name__ == "__main__":
    asyncio.run(main())
