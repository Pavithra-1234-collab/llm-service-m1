
from services.gemini import generate_response as gemini_response
from services.groq import generate_response as groq_response
from services.nvidia import generate_response as nvidia_response


def get_response(message):

    # Try Gemini first
    try:
        print("Trying Gemini...")
        return gemini_response(message)

    except Exception as e:
        print("Gemini failed:", e)

    # If Gemini fails, try Groq
    try:
        print("Trying Groq...")
        return groq_response(message)

    except Exception as e:
        print("Groq failed:", e)

    # If Groq fails, try NVIDIA
    try:
        print("Trying NVIDIA...")
        return nvidia_response(message)

    except Exception as e:
        print("NVIDIA failed:", e)

    # If all providers fail
    raise Exception("All AI providers are currently unavailable.")
