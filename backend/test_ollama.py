import ollama

response = ollama.chat(
    model="qwen3:4b",
    messages=[
        {
            "role": "user",
            "content": "Suggest one science fiction movie and explain why I should watch it."
        }
    ]
)

print(response.message.content)