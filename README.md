# LLM Service M1 – Multi-Provider AI Backend

A FastAPI-based LLM service that integrates multiple AI providers — **Google Gemini, Groq, and NVIDIA** — with automatic fallback routing, response caching, text extraction, and a React-based chat interface.

The project demonstrates how to build and deploy a backend service that can communicate with multiple LLM providers and continue serving requests when one provider is unavailable.

## Live Demo

| Component | Link |
|---|---|
| **Frontend – AI Chat Interface** | https://llm-service-m1-frontend-v91l.vercel.app/ |
| **Backend – Render** | https://llm-service-m1-2.onrender.com/ |
| **API Documentation – Swagger** | https://llm-service-m1-2.onrender.com/docs |
| **GitHub Repository** | https://github.com/Pavithra-1234-collab/llm-service-m1 |

> **Note:** The backend is hosted on Render's free tier and may take some time to respond when waking up after a period of inactivity.

## Features

- **Multi-Provider Integration:** Connects Google Gemini, Groq, and NVIDIA through their APIs.
- **Automatic Fallback Routing:** Tries Gemini first, then Groq, and finally NVIDIA if a provider fails.
- **Chat API:** Accepts user messages and returns responses through a streaming HTTP response.
- **Text Extraction API:** Extracts structured information such as a person's name, amount, and date from unstructured text.
- **Response Caching:** Stores previous responses and reuses them for repeated questions to avoid unnecessary provider calls.
- **React Frontend:** Provides a simple chat interface to interact with the backend.
- **Docker Support:** Includes a Dockerfile to build and run the service in a container.
- **Cloud Deployment:** Backend deployed on Render and frontend deployed on Vercel.

## Tech Stack

| Area | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, Vite, CSS |
| AI Providers | Google Gemini, Groq, NVIDIA |
| Data Validation | Pydantic |
| API Testing | Swagger UI, Postman |
| HTTP Client | Requests |
| Containerization | Docker |
| Backend Hosting | Render |
| Frontend Hosting | Vercel |
| Version Control | Git, GitHub |

## System Architecture

```text
                 User
                  |
                  v
          React Frontend
             (Vercel)
                  |
                  v
          FastAPI Backend
              (Render)
                  |
          +-------+-------+
          |               |
          v               v
       /chat            /extract
          |               |
          v               v
     Response Cache   Extraction Prompt
          |
     Cache Miss?
          |
          v
     Fallback Router
          |
          v
      Google Gemini
          |
       If failed
          v
         Groq
          |
       If failed
          v
        NVIDIA
          |
          v
      Final Response
          |
          v
      React Frontend
```

## API Endpoints

### 1. Home – GET `/`

Checks whether the backend service is running.

**Request:**
```http
GET /
```

**Example response:**
```json
{
  "message": "LLM Service is running!"
}
```

### 2. Chat – POST `/chat`

Accepts a message and returns the generated response as a streaming HTTP response.

**Request:**
```http
POST /chat
Content-Type: application/json
```

**Request body:**
```json
{
  "message": "Explain artificial intelligence in simple words"
}
```

The backend checks the cache first. If the question is already cached, it reuses the saved response. Otherwise, it calls the fallback router and stores the generated answer.

### 3. Extract – POST `/extract`

Extracts structured information from unstructured text.

**Request:**
```http
POST /extract
Content-Type: application/json
```

**Request body:**
```json
{
  "text": "Rahul paid 500 rupees on 3 December 2026"
}
```

**Example response:**
```json
{
  "extracted_data": {
    "name": "Rahul",
    "amount": 500,
    "date": "2026-12-03"
  }
}
```

The extracted fields are validated using Pydantic.

## Fallback Routing Logic

The service uses a sequential fallback mechanism to improve availability.

1. First, the request is sent to **Google Gemini**.
2. If Gemini fails, the service tries **Groq**.
3. If Groq also fails, the service tries **NVIDIA**.
4. If all three providers fail, the service returns an error indicating that the providers are unavailable.

This allows the application to attempt another provider instead of depending on a single LLM service.

## Response Caching

A simple in-memory cache is implemented using a Python dictionary.

- When a request arrives, the cache is checked first.
- If the same message exists, the stored answer is returned.
- If it does not exist, the fallback router generates a response.
- The new response is saved for future requests.

**Note:** The current cache is in-memory. Cached responses are cleared when the backend process restarts and are not shared across multiple server instances.

## Model Latency Comparison

The following values were recorded during one local test using the same prompt:

**Prompt:** "Explain AI in two simple sentences."

| Provider | Model | Recorded Latency |
|---|---|---:|
| Google Gemini | gemini-3.5-flash-lite | 3.31 seconds |
| Groq | llama-3.3-70b-versatile | 0.77 seconds |
| NVIDIA | minimaxai/minimax-m3.1-flash | 3.65 seconds |

> These are single-run measurements from the development environment, not guaranteed or averaged performance benchmarks. Actual latency can vary depending on network conditions, provider load, and model availability.

## Project Structure

```text
llm-service-m1/
│
├── main.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── .env.example
├── README.md
│
├── services/
│   ├── gemini.py
│   ├── groq.py
│   └── nvidia.py
│
├── routers/
│   ├── chat.py
│   └── extract.py
│
├── utils/
│   ├── cache.py
│   └── fallback.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
└── test files/
    ├── test_gemini.py
    ├── test_groq.py
    ├── test_nvidia.py
    ├── test_stream.py
    └── test_latency.py
```

## Local Setup and Installation

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- Git
- Docker (optional, for containerized execution)
- API keys for Google Gemini, Groq, and NVIDIA

### 1. Clone the Repository

```bash
git clone https://github.com/Pavithra-1234-collab/llm-service-m1.git
cd llm-service-m1
```

### 2. Create and Activate a Virtual Environment

**Windows PowerShell:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root and add your API keys:

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
NVIDIA_API_KEY=your_nvidia_api_key
```

Never commit your `.env` file or expose API keys in the frontend or public repository.

### 5. Run the Backend

```bash
uvicorn main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Run the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

The React application will be available at:

```text
http://localhost:5173
```

## Docker Setup

Build the Docker image from the project root:

```bash
docker build -t llm-service .
```

Run the container:

```bash
docker run -p 8000:8000 --env-file .env llm-service
```

Access the API documentation at:

```text
http://localhost:8000/docs
```

## Deployment

| Component | Platform |
|---|---|
| Backend API | Render |
| Frontend Application | Vercel |
| Source Code | GitHub |

The backend API keys are configured as environment variables in Render. The frontend communicates with the deployed backend API.

## Key Learning Outcomes

Through this project, I gained practical experience in:

- Building REST APIs using FastAPI.
- Integrating multiple LLM providers.
- Implementing fallback mechanisms for provider failures.
- Creating a basic response caching system.
- Extracting structured data from natural language.
- Working with HTTP streaming responses.
- Managing API keys using environment variables.
- Building a React frontend and connecting it to a backend.
- Containerizing applications using Docker.
- Deploying full-stack applications using Render and Vercel.
- Using Git and GitHub for version control.

## Future Improvements

- Implement persistent caching using Redis.
- Add authentication and rate limiting.
- Improve error handling and provider health monitoring.
- Implement true provider-token streaming.
- Add logging and monitoring for provider latency and failures.
- Expand the extraction API to support additional data fields.

---

**Project:** LLM Service M1 – Multi-Provider AI Backend  
**Author:** Pavithra  
**Repository:** [llm-service-m1](https://github.com/Pavithra-1234-collab/llm-service-m1)