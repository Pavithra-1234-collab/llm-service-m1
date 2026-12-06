
import requests

url = "http://127.0.0.1:8000/chat"

payload = {
    "message": "Explain artificial intelligence in simple words"
}

response = requests.post(
    url,
    json=payload,
    stream=True
)

print("Streaming response:\n")

for chunk in response.iter_content(
    chunk_size=None,
    decode_unicode=True
):
    if chunk:
        print(chunk, end="", flush=True)

print("\n\nStreaming completed!")
