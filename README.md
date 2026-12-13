# LLM Service M1 + M2 — Multi-Provider AI Backend & Document RAG

A FastAPI-based AI backend integrating multiple LLM providers — **Google Gemini, Groq, and NVIDIA** — with automatic fallback routing, response caching, structured text extraction, and a document-based Retrieval-Augmented Generation (RAG) system.

This project combines multi-provider LLM integration with document intelligence, allowing users to interact with AI models and ask questions about public marine fisheries and oceanographic research documents.

## Live Demo

| Component | Link |
|---|---|
| **Frontend – AI Chat Interface** | https://llm-service-m1-frontend-v91l.vercel.app/ |
| **Backend – Render** | https://llm-service-m1-2.onrender.com/ |
| **API Documentation – Swagger** | https://llm-service-m1-2.onrender.com/docs |
| **GitHub Repository** | https://github.com/Pavithra-1234-collab/llm-service-m1 |

> **Note:** The backend is hosted on Render's free tier and may take some time to respond when waking up after inactivity.

---

# 1. Project Overview

The project is developed in two major modules.

### M1 — Multi-Provider AI Backend

A FastAPI service that integrates multiple AI providers and provides automatic fallback routing when a provider fails.

Features:
- Google Gemini, Groq, and NVIDIA API integration.
- Automatic fallback routing.
- Chat API with streaming HTTP responses.
- Structured information extraction.
- Response caching.
- React-based chat interface.
- Docker support.
- Render and Vercel deployment.

### M2 — Document-Based RAG System

An extension of the backend that enables users to ask questions about public marine fisheries and research documents.

Features:
- PDF text and table extraction.
- OCR experiments for scanned documents.
- Text chunking with overlap.
- Semantic vector search.
- BM25 keyword retrieval.
- Hybrid search using Reciprocal Rank Fusion (RRF).
- Gemini-based reranking.
- Relevance checking.
- Document-grounded answer generation.
- Page-level citations.
- Session-based conversation history.
- Unsupported-question handling.

---

# 2. M1 — Multi-Provider AI Backend

## Features

- **Multi-Provider Integration:** Connects Google Gemini, Groq, and NVIDIA through their APIs.
- **Automatic Fallback Routing:** Tries Gemini first, then Groq, and finally NVIDIA if a provider fails.
- **Chat API:** Accepts user messages and returns responses through a streaming HTTP response.
- **Text Extraction API:** Extracts structured information such as a person's name, amount, and date from unstructured text.
- **Response Caching:** Stores previous responses and reuses them for repeated questions.
- **React Frontend:** Provides a simple chat interface.
- **Docker Support:** Includes a Dockerfile for containerized execution.
- **Cloud Deployment:** Backend deployed on Render and frontend deployed on Vercel.

## M1 System Architecture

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
        /chat           /extract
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
```

## Fallback Routing Logic

The service uses sequential fallback routing to improve availability.

1. The request is sent to Google Gemini.
2. If Gemini fails, the service tries Groq.
3. If Groq also fails, the service tries NVIDIA.
4. If all providers fail, the service returns an error indicating that the providers are unavailable.

## Response Caching

A simple in-memory cache is implemented using a Python dictionary.

- When a request arrives, the cache is checked first.
- If the same message exists, the stored response is returned.
- Otherwise, the fallback router generates a response.
- The new response is saved for future requests.

**Limitation:** The current cache is in-memory. Cached responses are cleared when the backend process restarts and are not shared across multiple server instances.

## Model Latency Comparison

The following values were recorded during one local test using the same prompt.

**Prompt:** "Explain AI in two simple sentences."

| Provider | Model | Recorded Latency |
|---|---|---:|
| Google Gemini | gemini-3.5-flash-lite | 3.31 seconds |
| Groq | llama-3.3-70b-versatile | 0.77 seconds |
| NVIDIA | minimaxai/minimax-m3.1-flash | 3.65 seconds |

> These are single-run measurements, not averaged performance benchmarks. Actual latency may vary depending on network conditions and provider availability.

---

# 3. M2 — Document-Based RAG System

## Problem Statement

Traditional LLM applications generate answers from their pretrained knowledge and may not have access to specific information contained in a user's documents.

The M2 module implements Retrieval-Augmented Generation (RAG) to retrieve relevant information from a collection of marine fisheries and research documents before generating an answer.

The system combines semantic retrieval and keyword-based retrieval to identify relevant document chunks, reranks the retrieved results, checks their relevance, and generates answers with page citations.

## M2 RAG Architecture

```text
       Public Research Documents
                  |
                  v
          PDF Document Parsing
       PyMuPDF | pdfplumber | OCR
                  |
                  v
          Extracted Text & Tables
                  |
                  v
               Chunking
          1000 Characters
          150 Overlap
                  |
                  v
          Gemini Embeddings
             3072 Dimensions
                  |
          +-------+-------+
          |               |
          v               v
      Vector Search    BM25 Search
          |               |
          +-------+-------+
                  |
                  v
          Hybrid Retrieval
             (RRF)
                  |
                  v
          Gemini Reranking
                  |
                  v
           Relevance Gate
              /       \
         Relevant   Irrelevant
            |           |
            v           v
      Answer Generation  I don't know
            |
            v
       Page Citations
            |
            v
         /answer API
            |
            v
           Render
```

## 3.1 Document Parsing and Extraction

The system processes public marine fisheries documents, including:

- CMFRI Annual Report 2023.
- Marine Fish Landings in India 2024.
- Marine Fish Landings in India 2025.

Multiple parsing approaches were experimented with to understand their performance on ordinary text, tables, scanned pages, and visual content.

| Tool | Purpose |
|---|---|
| PyMuPDF | PDF text extraction and table-related extraction |
| pdfplumber | PDF text and table extraction with different strategies |
| Tesseract OCR | Text extraction from scanned pages |
| Gemini Vision | Experiments with visual pages and complex tables |

### Parsing observations

- PyMuPDF worked well for ordinary text, but some complex tables had merged or imperfect cell boundaries.
- pdfplumber produced different results depending on the table extraction strategy.
- Tesseract OCR was tested as a fallback for pages with limited native text.
- Gemini Vision produced useful results for selected visual pages and complex tables.

Extracted values from complex tables and scanned pages require verification against the original documents.

## 3.2 Chunking

After extraction, the document content is divided into smaller chunks to make retrieval more efficient.

**Chunking configuration:**

| Parameter | Value |
|---|---:|
| Chunk size | 1000 characters |
| Chunk overlap | 150 characters |
| Total pages processed | 286 |
| Total chunks generated | 1,060 |

Paragraph-oriented chunking is used to preserve contextual relationships between sentences.

The overlapping content helps retain information across chunk boundaries.

## 3.3 Embeddings

Each chunk is converted into a numerical vector representation to support semantic similarity search.

**Embedding model:** `gemini-embedding-001`

| Property | Value |
|---|---|
| Model | Gemini Embedding 001 |
| Dimensions | 3072 |
| Total embeddings | 1060 |
| Output format | NumPy array |

The generated embeddings and corresponding metadata are saved for reuse.

## 3.4 Vector Search

Vector search retrieves document chunks based on semantic similarity.

Implementation:
- Embeds the user's query.
- Calculates cosine similarity between the query vector and stored document vectors.
- Sorts chunks by similarity.
- Returns the top matching chunks.

Cosine similarity is calculated as:

```text
                 A . B
Similarity = ---------------
              ||A|| * ||B||
```

Implementation: NumPy cosine similarity.

## 3.5 BM25 Keyword Search

BM25 is used to retrieve chunks based on keyword relevance.

It helps identify exact terms, names, species, figures, and phrases that may not rank highly through semantic similarity alone.

Implementation:
- Uses `rank-bm25`.
- Tokenizes document chunks and user queries.
- Calculates keyword relevance scores.
- Returns ranked document chunks.

## 3.6 Hybrid Search — Reciprocal Rank Fusion

Vector search and BM25 search complement each other.

- Vector search identifies semantically related content.
- BM25 identifies keyword-based matches.

The two ranked lists are combined using Reciprocal Rank Fusion.

Formula:

```text
             1
RRF(d) = SUM ------
           K + rank(d)
```

Where:

- `d` represents a document chunk.
- `rank(d)` is its position in a retrieval list.
- `K = 60` is the ranking constant.

Hybrid search combines both retrieval approaches to improve candidate retrieval.

## 3.7 Reranking

The hybrid search results are passed to a reranking stage.

The Gemini API evaluates the relevance of retrieved chunks against the original question and reorders them.

The current deployed pipeline retrieves up to 30 hybrid-search candidates and reranks them before selecting the top five chunks for answer generation.

## 3.8 Relevance Gate

Before generating the final answer, the system checks whether the retrieved context contains sufficient relevant information.

The relevance gate returns a relevance decision.

- If the context is relevant, the system proceeds to answer generation.
- If the context is insufficient or unrelated, the system returns an explicit refusal response.

This helps prevent unsupported answers.

## 3.9 Answer Generation and Citations

The final answer is generated using Gemini with the retrieved document context.

The answer-generation prompt instructs the model to:
- Use the retrieved document context.
- Avoid unsupported external information.
- Interpret extracted tables carefully.
- Preserve numeric values and units.
- Include relevant page references.
- Admit when the documents do not contain enough information.

The `/answer` endpoint also supports session-based conversation history for follow-up questions.

---

# 4. M2 API — Document Question Answering

### POST `/answer`

The endpoint accepts a question and a session ID.

**Example request:**

```json
{
  "question": "What was India's mainland marine fish landing in 2023?",
  "session_id": "render_test_1"
}
```

**Example response:**

```json
{
  "question": "What was India's mainland marine fish landing in 2023?",
  "answer": "India's estimated marine fish landings along the mainland in 2023 were 3.53 million tonnes [Page 9].",
  "citations": [
    {
      "page": 9,
      "chunk_id": 19
    }
  ],
  "session_id": "render_test_1"
}
```

The citations array can contain multiple page and chunk references.

## Unsupported Question Handling

The system was tested with a question outside the fisheries document collection.

**Request:**

```json
{
  "question": "Who is the President of France?",
  "session_id": "render_negative_test"
}
```

**Observed response:**

```json
{
  "question": "Who is the President of France?",
  "answer": "I don't know. The document does not contain enough relevant information.",
  "citations": [],
  "session_id": "render_negative_test"
}
```

This demonstrates the relevance gate's ability to reject an unsupported question.

---

# 5. Dataset and Generated Artifacts

The M2 module uses public marine fisheries documents.

Recorded processing results:

| Metric | Result |
|---|---:|
| Pages processed | 286 |
| Chunks generated | 1,060 |
| Embeddings generated | 1,060 |
| Embedding dimensions | 3,072 |

The generated runtime artifacts are organized as follows:

```text
documents/
└── parsed/
    ├── chunks.json
    └── embeddings/
        ├── embeddings.npy
        └── metadata.json
```

- `chunks.json` contains the chunk data used by BM25.
- `embeddings.npy` contains the numerical embedding vectors.
- `metadata.json` contains corresponding chunk IDs, page numbers and text.

The original PDFs and other working files are excluded from the GitHub repository. The generated runtime artifacts are included because the deployed application requires them.

---

# 6. Evaluation

A golden dataset containing 30 questions was created to evaluate the RAG pipeline.

The dataset includes different types of questions to test retrieval and answer generation.

| Category | Number of Questions |
|---|---:|
| Text-based questions | 12 |
| Table-based questions | 6 |
| Scanned-page / chart-based questions | 6 |
| Unanswerable questions | 6 |
| **Total** | **30** |

## Recorded Evaluation Results

| Result | Count |
|---|---:|
| Passed | 18 |
| Needs manual review | 6 |
| API/network errors | 6 |
| **Total** | **30** |

**Observed pass rate: 60% (18/30).**

Average latency during the recorded evaluation run: approximately 5.50 seconds.

### Evaluation observations

- Text-based questions tested factual retrieval from document content.
- Table-based questions tested extraction and interpretation of numerical values.
- Scanned-page and chart-based questions tested visually extracted information.
- Unanswerable questions tested the system's ability to reject unsupported queries.

Six requests encountered API or network errors, while six answers required manual review.

The evaluation script uses basic normalized keyword and substring matching along with refusal checks. It is a preliminary evaluator rather than a complete semantic evaluation system.

A later integration test successfully retrieved the silver pomfret landing value of 21,585 from page 22 after improvements to retrieval depth and table-reading instructions. This later test was not included in the original 30-question evaluation run.

Detailed evaluation report: `evaluation/report.md`.

---

# 7. GitHub Actions — CI Validation

The project includes a GitHub Actions workflow:

`.github/workflows/rag-evaluation.yml`

The workflow runs automatically on:
- Pushes to the `main` branch.
- Pull requests targeting `main`.
- Manual workflow dispatch.

### Current CI workflow

1. Checks out the GitHub repository.
2. Sets up Python 3.11.
3. Installs project dependencies.
4. Validates that the golden dataset contains exactly 30 questions.
5. Checks Python syntax by compiling `evaluation/eval.py`.

The workflow has completed successfully.

**Note:** The current workflow performs dependency, dataset and syntax validation. It does not execute the full 30-question RAG evaluation or make Gemini API calls.

---

# 8. M1 + M2 Technology Stack

| Area | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, Vite, CSS |
| AI providers | Google Gemini, Groq, NVIDIA |
| Embeddings | Gemini Embedding API |
| PDF processing | PyMuPDF, pdfplumber |
| OCR | Tesseract / pytesseract |
| Vector operations | NumPy |
| Keyword retrieval | rank-bm25 |
| Hybrid retrieval | Reciprocal Rank Fusion |
| Reranking | Gemini API |
| Relevance checking | Gemini API |
| Data validation | Pydantic |
| HTTP client | Requests |
| API testing | Swagger UI, Postman |
| Containerization | Docker |
| Backend hosting | Render |
| Frontend hosting | Vercel |
| CI | GitHub Actions |
| Version control | Git, GitHub |

---

# 9. Project Structure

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
│   ├── extract.py
│   └── answer.py
│
├── utils/
│   ├── cache.py
│   └── fallback.py
│
├── documents/
│   └── parsed/
│       ├── chunks.json
│       └── embeddings/
│           ├── embeddings.npy
│           └── metadata.json
│
├── evaluation/
│   ├── golden.json
│   ├── eval.py
│   └── report.md
│
├── .github/
│   └── workflows/
│       └── rag-evaluation.yml
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── bm25_search.py
├── vector_search.py
├── hybrid_search.py
├── reranker.py
├── relevance_gate.py
├── retrieval.py
├── chunking.py
└── document_parser.py
```

*Some local experiment files and generated working files are not tracked in Git.*

---

# 10. Local Setup and Installation

## Prerequisites

- Python 3.11 or compatible supported version.
- Node.js and npm.
- Git.
- API keys for Google Gemini, Groq and NVIDIA.
- Tesseract OCR installed locally for OCR experiments.
- Docker (optional).

## Step 1 — Clone the repository

```bash
git clone https://github.com/Pavithra-1234-collab/llm-service-m1.git
cd llm-service-m1
```

## Step 2 — Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

## Step 3 — Install dependencies

```powershell
python -m pip install -r requirements.txt
```

Alternatively, using uv:

```powershell
uv pip install -r requirements.txt
```

## Step 4 — Configure environment variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
NVIDIA_API_KEY=your_nvidia_api_key
```

Never commit your `.env` file or expose API keys in the frontend or public repository.

## Step 5 — Run the backend

```powershell
python -m uvicorn main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

The RAG endpoints require the generated chunk and embedding artifacts and a valid Gemini API key.

## Step 6 — Run the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

The Vite development server normally runs at:

```text
http://localhost:5173
```

---

# 11. Docker Setup

Build the Docker image from the project root:

```bash
docker build -t llm-service .
```

Run the container:

```bash
docker run -p 8000:8000 --env-file .env llm-service
```

Access Swagger documentation:

```text
http://localhost:8000/docs
```

---

# 12. Deployment

| Component | Platform |
|---|---|
| Backend API | Render |
| Frontend application | Vercel |
| Source code | GitHub |
| Generated RAG artifacts | GitHub |

The Render backend loads the chunk and embedding artifacts from the repository at startup.

API credentials are configured as environment variables in Render rather than stored in the repository.

---

# 13. Known Limitations

1. Embeddings are generated using the Gemini cloud API rather than a local embedding model.
2. Reranking and relevance checking currently depend on Gemini APIs.
3. API quotas and network availability can affect evaluation.
4. OCR and complex table extraction require manual verification.
5. The evaluation script uses basic text matching instead of full semantic scoring.
6. The citations list may include retrieved chunks that were not directly used in the final answer.
7. Conversation history is stored in application memory and is not persistent across backend restarts.
8. The current GitHub Actions workflow validates dependencies, dataset size and Python syntax but does not execute the complete RAG evaluation.

---

# 14. Future Improvements

- Integrate local embedding models.
- Explore local cross-encoder reranking.
- Improve OCR and extraction for complex tables and scanned charts.
- Implement semantic answer evaluation.
- Add numeric tolerance and citation-grounding checks.
- Improve API retry and quota handling.
- Add persistent conversation history using a database or Redis.
- Extend GitHub Actions to run automated end-to-end RAG evaluation.

---

# Key Learning Outcomes

Through M1 and M2, I gained practical experience in:

- Building REST APIs using FastAPI.
- Integrating multiple LLM providers.
- Implementing fallback mechanisms and response caching.
- Extracting structured data from natural language.
- Processing PDF documents and scanned content.
- Working with text chunking and embeddings.
- Implementing vector and keyword-based retrieval.
- Combining retrieval methods using RRF.
- Building a RAG pipeline with reranking and relevance checking.
- Generating document-grounded answers with citations.
- Evaluating RAG performance using a golden dataset.
- Automating validation using GitHub Actions.
- Containerizing applications using Docker.
- Deploying applications using Render and Vercel.

---

**Project:** LLM Service M1 + M2 — Multi-Provider AI Backend & Document RAG

**Author:** Pavithra

**GitHub:** https://github.com/Pavithra-1234-collab/llm-service-m1
