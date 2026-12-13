
import ollama

from movie_tools import search_movies, find_showtimes


# 1. Define available tools
tools = [
    {
        "type": "function",
        "function": {
            "name": "search_movies",
            "description": "Search movies in the database by genre.",
            "parameters": {
                "type": "object",
                "properties": {
                    "genre": {
                        "type": "string",
                        "description": "The genre of movies to search for."
                    }
                },
                "required": ["genre"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "find_showtimes",
            "description": "Find showtimes for a movie from the database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "movie_title": {
                        "type": "string",
                        "description": "The title of the movie to find showtimes for."
                    }
                },
                "required": ["movie_title"]
            }
        }
    }
]


# 2. Get the user's request
messages = [
    {
        "role": "user",
        "content": "Find showtimes for Inception."
    }
]


# 3. Send request to Qwen
response = ollama.chat(
    model="qwen3:4b",
    messages=messages,
    tools=tools
)

print("Tool Requests:")
print(response.message.tool_calls)


# 4. Check whether Qwen requested a tool
if not response.message.tool_calls:
    print("\nAI Response:")
    print(response.message.content)

else:

    # 5. Execute the requested tools
    for tool_call in response.message.tool_calls:

        tool_name = tool_call.function.name
        arguments = tool_call.function.arguments

        try:
            if tool_name == "search_movies":
                results = search_movies(arguments["genre"])

            elif tool_name == "find_showtimes":
                results = find_showtimes(arguments["movie_title"])

            else:
                results = {"error": "Unknown tool requested"}

        except Exception as error:
            results = {"error": str(error)}

        print("\nDatabase Results:")
        print(results)

        # 6. Send the tool request and result back to Qwen
        messages.append(response.message)

        messages.append({
            "role": "tool",
            "name": tool_name,
            "content": str(results)
        })

        # 7. Get Qwen's final response
        response = ollama.chat(
            model="qwen3:4b",
            messages=messages,
            tools=tools
        )

        print("\nAI Response:")
        print(response.message.content)
