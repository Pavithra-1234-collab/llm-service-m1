
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

image_path = Path("documents/parsed/ocr/page_images/page_157.png")

with open(image_path, "rb") as f:
    image_bytes = f.read()

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=[
        types.Part.from_bytes(
            data=image_bytes,
            mime_type="image/png"
        ),
"""
Carefully inspect this page from the CMFRI Annual Report 2023.

Extract the following information:

1. Main heading and subheadings.
2. Important statistics and numerical values.
3. State-wise fish landing valuation.
4. Species-wise fish landing valuation.
5. Comparisons between 2022 and 2023.
6. Any important percentages or conclusions.

For chart data, identify the category and its corresponding value.
Preserve the units exactly as shown.

Do not guess missing or unclear values.
Mark unreadable information as [unclear].

Return the results in a structured format.
"""
    ]
)

print("Response object:", response)
print("Response text:", repr(response.text))
print("Prompt feedback:", response.prompt_feedback)
print("Candidates:", response.candidates)
