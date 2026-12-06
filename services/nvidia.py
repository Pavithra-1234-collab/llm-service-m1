
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("NVIDIA_API_KEY")

if not api_key:
    raise ValueError("NVIDIA_API_KEY not found. Check your .env file!")

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=api_key
)


def generate_response(message):
    response = client.chat.completions.create(
        model="minimaxai/minimax-m3.1-flash",
        messages=[
            {
                "role": "user",
                "content": message
            }
        ],
        max_tokens=300
    )

    return response.choices[0].message.content
