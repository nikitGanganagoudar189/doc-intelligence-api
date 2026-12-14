import os
from typing import Optional
from google import genai
from google.genai import types

from app.schemas import ExtractedDocumentData


DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def _get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY (or GOOGLE_API_KEY) in environment.")
    return genai.Client(api_key=api_key)


def extract_document_data(
    file_bytes: bytes,
    filename: str,
    content_type: Optional[str] = None,
) -> ExtractedDocumentData:
    client = _get_client()

    mime_type = content_type or "application/octet-stream"
    if mime_type == "application/octet-stream" and filename.lower().endswith(".pdf"):
        mime_type = "application/pdf"
    elif mime_type == "application/octet-stream" and filename.lower().endswith(".txt"):
        mime_type = "text/plain"

    prompt = (
        "Analyze the attached document carefully and extract structured fields. "
        "If a field is not present in the document, return null (or 0 for line_item_count). "
        "Keep the summary concise (1-2 sentences)."
    )

    contents = [
        types.Part.from_bytes(data=file_bytes, mime_type=mime_type),
        prompt,
    ]

    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ExtractedDocumentData,
            
        ),
    )

    if response.parsed is not None and isinstance(response.parsed, ExtractedDocumentData):
        return response.parsed

    if not response.text:
        raise ValueError("Gemini returned an empty response during extraction.")

    return ExtractedDocumentData.model_validate_json(response.text)
