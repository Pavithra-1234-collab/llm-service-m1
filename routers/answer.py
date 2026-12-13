
import os
from typing import Optional

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from google import genai

from hybrid_search import hybrid_search
from reranker import rerank
from relevance_gate import check_relevance

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

router = APIRouter()

conversation_history = {}


class AnswerRequest(BaseModel):
    question: str
    session_id: Optional[str] = "default"


def contextualize_question(question, history):
    """
    Convert a follow-up question into a standalone
    search query using previous conversation.
    """

    if not history:
        return question

    history_text = ""

    for message in history[-10:]:
        history_text += (
            f"\n{message['role']}: {message['content']}"
        )

    prompt = f"""
Convert the current question into a standalone search query.

Use the conversation history only to understand references
such as "it", "that figure", "which one", etc.

Do not answer the question.
Do not add facts that are not present in the conversation.
If the question is already standalone, return it unchanged.

CONVERSATION HISTORY:
{history_text}

CURRENT QUESTION:
{question}

Return only the standalone search query.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not response.text or not response.text.strip():
        return question

    return response.text.strip()


@router.post("/answer")
def generate_answer(request: AnswerRequest):

    question = request.question.strip()
    session_id = request.session_id or "default"

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        # 1. Load previous conversation
        history = conversation_history.get(
            session_id,
            []
        )

        # 2. Convert follow-up into standalone query
        search_query = contextualize_question(
            question,
            history
        )

        print("Original question:", question)
        print("Contextualized query:", search_query)

       # 3. Hybrid retrieval
        # 3. Hybrid retrieval
        retrieved_chunks = hybrid_search(
            search_query,
            top_k=30
        )

        # 4. Reranking
        reranked_chunks = rerank(
            search_query,
            retrieved_chunks,
            top_k=5
        )

        # 5. Relevance checking
        gate_result = check_relevance(
            search_query,
            reranked_chunks
        )

        if gate_result["status"] == "error":
            raise HTTPException(
                status_code=503,
                detail="Relevance checking service unavailable."
            )

        if not gate_result["relevant"]:
            answer = (
                "I don't know. The document does not contain "
                "enough relevant information."
            )

            history.extend([
                {"role": "user", "content": question},
                {"role": "assistant", "content": answer}
            ])

            conversation_history[session_id] = history[-10:]

            return {
                "question": question,
                "answer": answer,
                "citations": [],
                "session_id": session_id
            }

        # 6. Prepare document context and citations
        context = ""
        citations = []

        for chunk in reranked_chunks:
            context += (
                f"\n\nPage {chunk['page_number']}:\n"
                f"{chunk['text']}"
            )

            citation = {
                "page": chunk["page_number"],
                "chunk_id": chunk["chunk_id"]
            }

            if citation not in citations:
                citations.append(citation)

        # 7. Prepare conversation history
        history_text = ""

        for message in history[-10:]:
            history_text += (
                f"\n{message['role']}: "
                f"{message['content']}"
            )

        # 8. Generate answer
        prompt = f"""
        
You are a marine fisheries research assistant.
Answer questions using ONLY the supplied document context.

DOCUMENT CONTEXT:
{context}

PREVIOUS CONVERSATION:
{history_text}

USER QUESTION:
{question}

STANDALONE SEARCH QUERY:
{search_query}

IMPORTANT TABLE READING RULES:
1. The document context may contain extracted tables represented as
   text with values separated by vertical bars (|).
2. Read table headers, row labels, and numeric values carefully.
3. A species name and its corresponding number in the same table row
   represent that species' recorded value.
4. Do not ignore numeric values simply because they appear in
   extracted table text.
5. Preserve the units and meaning of the source data.

ANSWERING RULES:
1. Answer the user's question directly using only the context.
2. Do not invent or estimate missing statistics.
3. Include the supporting page citation, such as [Page 22].
4. If the exact answer is present in a table, use it.
5. If the answer is not supported, clearly say "I don't know."
6. Keep the answer concise.

"""

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        answer = response.text

        if not answer or not answer.strip():
            raise HTTPException(
                status_code=503,
                detail="The answer generation model returned an empty response."
            )

        # 9. Save conversation history
        history.extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer}
        ])

        conversation_history[session_id] = history[-10:]

        return {
            "question": question,
            "answer": answer,
            "citations": citations,
            "session_id": session_id
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
