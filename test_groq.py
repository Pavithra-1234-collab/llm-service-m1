
from services.groq import generate_response

answer = generate_response(
    "Explain AI in two simple sentences."
)

print("Groq Response:")
print(answer)
