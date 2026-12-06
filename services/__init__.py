import os

from dotenv import load_dotenv

load_dotenv()


class ProviderError(Exception):
    """Raised when an LLM provider cannot complete a request."""


def get_provider_config(provider: str) -> tuple[str, str, str]:
    configs = {
        "gemini": (
            os.getenv("GEMINI_API_KEY", ""),
            os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
            "https://generativelanguage.googleapis.com/v1beta",
        ),
        "groq": (
            os.getenv("GROQ_API_KEY", ""),
            os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            "https://api.groq.com/openai/v1",
        ),
        "nvidia": (
            os.getenv("NVIDIA_API_KEY", ""),
            os.getenv("NVIDIA_MODEL", "meta/llama-3.1-70b-instruct"),
            "https://integrate.api.nvidia.com/v1",
        ),
    }
    return configs[provider]


def get_request_timeout() -> float:
    try:
        timeout = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "30"))
    except ValueError as exc:
        raise ProviderError("REQUEST_TIMEOUT_SECONDS must be numeric.") from exc
    if timeout <= 0:
        raise ProviderError("REQUEST_TIMEOUT_SECONDS must be greater than zero.")
    return timeout
