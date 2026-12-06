
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from utils.fallback import get_response
from utils.cache import get_cached_response, save_response

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


def stream_words(answer):
    for word in answer.split():
        yield word + " "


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

    # Step 2: Call AI provider using fallback
    print("Cache MISS!")

    answer = get_response(message)

    # Step 3: Save the complete answer
    save_response(message, answer)

    # Step 4: Stream the answer word by word
    return StreamingResponse(
        stream_words(answer),
        media_type="text/plain"
    )
