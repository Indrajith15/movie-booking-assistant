
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# 1. Locate the MCP server
SERVER_SCRIPT = Path(__file__).parent / "movie_mcp_server.py"


# 2. Configure the server process
server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(SERVER_SCRIPT)]
)


# 3. Create the MCP client
async def main():

    # Launch server and establish stdio communication
    async with stdio_client(server_params) as (read, write):

        # Create client session
        async with ClientSession(read, write) as session:

            # Initialize MCP connection
            await session.initialize()

            print("Connected to Movie MCP Server!")

            # 4. Discover available MCP tools
            tools_result = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in tools_result.tools:
                print(f"\nTool name: {tool.name}")
                print(f"Description: {tool.description}")
                print(f"Input schema: {tool.input_schema}")

            # 5. Get genre from user
            genre = input("\nEnter a movie genre: ").strip()

            # 6. Invoke the MCP tool
            result = await session.call_tool(
                "search_movies_tool",
                arguments={"genre": genre}
            )

            # 7. Display execution result
            print("\nTool Execution Result:")

            for item in result.content:
                if item.type == "text":
                    print(item.text)

            # 8. Check whether the tool returned an error
            if result.is_error:
                print("\nThe MCP tool reported an error.")


# 9. Execute the client
if __name__ == "__main__":
    asyncio.run(main())
