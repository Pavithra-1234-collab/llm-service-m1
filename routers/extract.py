
import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from utils.fallback import get_response

router = APIRouter()


class ExtractRequest(BaseModel):
    text: str


class ExtractedData(BaseModel):
    name: str | None = None
    amount: float | None = None
    date: str | None = None


@router.post("/extract")
def extract(request: ExtractRequest):

    prompt = f"""
    Extract information from this text.

    Return ONLY valid JSON.
    Do not use markdown or code blocks.

    Required format:
    {{
        "name": "person name or null",
        "amount": 500,
        "date": "YYYY-MM-DD or null"
    }}

    Text: {request.text}
    """

    answer = get_response(prompt)

    try:
        data = json.loads(answer)
        result = ExtractedData.model_validate(data)

        return {"extracted_data": result.model_dump()}

    except (json.JSONDecodeError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="AI returned invalid structured data"
        )
