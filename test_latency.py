
import time

from services.gemini import generate_response as gemini
from services.groq import generate_response as groq
from services.nvidia import generate_response as nvidia


message = "Explain AI in two simple sentences."

providers = {
    "Gemini": gemini,
    "Groq": groq,
    "NVIDIA": nvidia
}

for name, generate in providers.items():

    try:
        start = time.perf_counter()

        answer = generate(message)

        end = time.perf_counter()

        latency = end - start

        print(f"\n{name}")
        print(f"Latency: {latency:.2f} seconds")
        print(f"Response: {answer[:100]}")

    except Exception as e:
        print(f"\n{name} failed: {e}")
