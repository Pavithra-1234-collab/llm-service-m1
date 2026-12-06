
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Get Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

# Create Gemini client
client = genai.Client(api_key=api_key)


# Normal Gemini response
def generate_response(message):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=message
    )

    return response.text


# Streaming Gemini response
def generate_response_stream(message):
    response = client.models.generate_content_stream(
        model="gemini-3.5-flash-lite",
        contents=message
    )

    for chunk in response:
        if chunk.text:
            yield chunk.text
