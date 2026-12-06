from services.gemini import generate_response

answer = generate_response(
    "Explain AI in two simple sentences."
)

print(answer)