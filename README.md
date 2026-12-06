# LLM Service

A FastAPI service that routes chat and structured extraction requests to
Gemini, Groq, or NVIDIA. It can fail over to another configured provider.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and add one or more provider API keys.
4. Start the server:

   ```powershell
   uvicorn main:app --reload
   ```

The API is at `http://localhost:8000`; interactive docs are at
`http://localhost:8000/docs`.

## Endpoints

### `GET /health`

Returns `{"status":"ok"}`.

### `POST /chat`

```json
{
  "messages": [
    {"role": "user", "content": "Explain FastAPI in one sentence."}
  ],
  "provider": "groq"
}
```

`provider` and `model` are optional. The response includes the provider used
and generated text. Successful chat responses are cached in memory for
`CACHE_TTL_SECONDS`.

### `POST /extract`

```json
{
  "text": "Ada Lovelace wrote notes on the Analytical Engine.",
  "fields": ["person", "work"]
}
```

Returns extracted values as JSON. Fields not found should have a `null` value.

## Configuration

Set provider API keys, model defaults, `DEFAULT_PROVIDER`,
`REQUEST_TIMEOUT_SECONDS`, and `CACHE_TTL_SECONDS` in `.env`. The default
provider is Groq, followed by Gemini and NVIDIA when configured. Keep `.env`
private; it is ignored by Git.

## Docker

```powershell
docker build -t llm-service .
docker run --env-file .env -p 8000:8000 llm-service
```

## Model Latency Comparison

Tested each provider independently using the same prompt:
"Explain AI in two simple sentences."

| Provider | Latency (seconds) | Status |
|---|---:|---|
| Gemini | 3.31 | Success |
| Groq | 0.77 | Success |
| NVIDIA | 3.65 | Success |

### Observation
Groq showed the lowest response latency in this test.
All three providers generated responses successfully.

Note: These measurements represent one test run.
Latency may vary depending on network conditions,
provider load, and model availability.
