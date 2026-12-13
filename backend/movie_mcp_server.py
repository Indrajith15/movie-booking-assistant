from mcp.server.mcpserver import MCPServer

from movie_tools import search_movies, find_showtimes


# 1. Create MCP server
mcp = MCPServer("Movie MCP Server")


# 2. Movie search tool
@mcp.tool()
def search_movies_tool(genre: str) -> list[dict]:
    """
    Search movies in the PostgreSQL database by genre.
    """
    results = search_movies(genre)
    return results


# 3. Showtime search tool
@mcp.tool()
def find_showtimes_tool(movie_title: str) -> list[dict]:
    """
    Find available showtimes for a movie.
    """
    results = find_showtimes(movie_title)
    return results


# 4. Start MCP server
if __name__ == "__main__":
    mcp.run()
