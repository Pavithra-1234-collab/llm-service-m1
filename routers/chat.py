
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from utils.fallback import get_response
from utils.cache import get_cached_response, save_response
from retrieval import retrieve_chunks

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


def stream_words(answer):
    for word in answer.split():
        yield word + " "


def build_rag_prompt(message):
    # Retrieve the 5 most relevant chunks
    chunks = retrieve_chunks(message, top_k=5)

    # Prepare context with source page numbers
    context = ""

    for chunk in chunks:
        context += (
            f"\nSource: CMFRI Annual Report 2023"
            f" | Page: {chunk['page_number']}\n"
            f"{chunk['text']}\n"
        )

    prompt = f"""
You are a helpful marine fisheries research assistant.

Answer the user's question using the provided context.

Instructions:
1. Give priority to the provided context.
2. Do not invent facts or statistics.
3. If the context does not contain the answer, clearly say so.
4. Keep the answer clear and easy to understand.
5. Mention the source page number when relevant.

CONTEXT:
{context}

USER QUESTION:
{message}

ANSWER:
"""

    return prompt


@router.post("/chat")
def chat(request: ChatRequest):

    message = request.message

    # Step 1: Check cache
    cached_answer = get_cached_response(message)

    if cached_answer:
        print("Cache HIT!")

        return StreamingResponse(
            stream_words(cached_answer),
            media_type="text/plain"
        )

    # Step 2: Retrieve context and build prompt
    print("Cache MISS!")
    print("Retrieving relevant chunks...")

    rag_prompt = build_rag_prompt(message)

    # Step 3: Call AI provider using fallback
    answer = get_response(rag_prompt)

    # Step 4: Save the complete answer
    save_response(message, answer)

    # Step 5: Stream the answer
    return StreamingResponse(
        stream_words(answer),
        media_type="text/plain"
    )
