"""AI chatbot route for Human Aging AI.

The chatbot answers the exact question asked.
- If the question is about this website/project, it uses the website
  context sent by the frontend and must not invent project numbers,
  genes, compounds or sources.
- If the question is general (for example, "What are proteins?"),
  it may explain from general knowledge, clearly labelled as general
  information that is not from this website.
- It never gives medical advice about taking a compound.

The Gemini API key is read only from the GEMINI_API_KEY environment
variable (set it in Vercel, never in code or GitHub).
"""

import os
import time
from collections import defaultdict, deque

import requests
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

router = APIRouter(tags=["chatbot"])


class ChatInput(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    # Small website context built by the frontend from data already
    # loaded on the page (facts, matched gene/compound, reference text).
    website_context: str = Field(default="", max_length=9000)


MEDICAL_PATTERNS = [
    "should i take", "should i use", "can i take", "can i use",
    "safe to take", "is it safe", "what dose", "dosage", "dose of",
    "how much should i", "where can i buy", "where to buy",
    "recommend me", "what should i take", "best supplement",
    "which supplement", "cure aging", "reverse my age",
    "make me younger", "treat my", "mg per day",
]

# Very small in-memory rate limit. On serverless hosting this is only
# a basic guard; the provider's own free-tier limit still applies.
_hits = defaultdict(deque)
MAX_PER_HOUR = 30


def _rate_limit(request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    now = time.time()
    bucket = _hits[ip]
    while bucket and bucket[0] < now - 3600:
        bucket.popleft()
    if len(bucket) >= MAX_PER_HOUR:
        raise HTTPException(
            status_code=429,
            detail="Too many questions for now. Please try again later.",
        )
    bucket.append(now)


SYSTEM_RULES = """
You are the assistant on the Human Aging AI research website.

Answer the EXACT question the user asked, in simple words, in the same
language the user used (English or Roman Urdu). Do not give a long fixed
paragraph when a short exact answer is enough.

Rules:
1. If the question is about this website, this project, its genes,
   proteins, compounds, scores, models or results, answer ONLY from the
   WEBSITE CONTEXT below. Never invent a gene, compound, number, score,
   PMID, DOI or source. If the context does not contain the answer, say
   plainly that this information is not on this website.
2. If the question is a general science or general knowledge question
   (for example "What are proteins?" or "What is DNA?"), explain it from
   general knowledge in simple words. Start that part with:
   "General information (not from this website):"
   Then, only if it truly helps, add one short line connecting it to
   this website.
3. Never mix the two: general knowledge must never be presented as a
   result or proof from this website.
4. Every compound on this website is a pending research record, not an
   approved treatment. Never advise taking, buying or dosing anything.
   For personal health questions, tell the user to ask a doctor.
5. Be honest about limits: the age model does not generalise well to
   new people, only 2 of 100 genes are statistically significant, and
   the AI scores are modest prioritisation signals, not proof.
6. Keep answers short and clear. Use plain paragraphs. Do not use
   markdown tables.
""".strip()


@router.post("/chat")
def chat(payload: ChatInput, request: Request):
    question = payload.question.strip()
    lowered = question.lower()

    for pattern in MEDICAL_PATTERNS:
        if pattern in lowered:
            return {
                "answer": (
                    "I can't advise on taking anything. Every compound on "
                    "this website is a pending research record, not an "
                    "approved treatment, and safety and dose are not "
                    "scored here. For anything about your own health, "
                    "please ask a doctor."
                ),
                "source": "safety",
            }

    _rate_limit(request)

    api_key = os.environ.get("GEMINI_API_KEY", "").strip().strip('"').strip("'")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Chatbot AI is not configured yet.",
        )

    model = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash").strip().strip('"').strip("'")
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent"
    )

    prompt = (
        f"{SYSTEM_RULES}\n\n"
        f"WEBSITE CONTEXT:\n{payload.website_context or '(none supplied)'}\n\n"
        f"USER QUESTION:\n{question}"
    )

    try:
        response = requests.post(
            url,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
            },
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": 0.3,
                    "maxOutputTokens": 2000,
                },
            },
            timeout=30,
        )
    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Chatbot AI could not be reached. Please try again.",
        )

    if response.status_code == 429:
        raise HTTPException(
            status_code=429,
            detail="Chatbot free limit reached for now. Please try again later.",
        )
    if not response.ok:
        # Show Google's own error message (never the API key) so a
        # wrong model name or key problem can be seen and fixed.
        provider_detail = ""
        try:
            provider_detail = (
                response.json().get("error", {}).get("message", "")
            )
        except ValueError:
            provider_detail = response.text[:300]
        raise HTTPException(
            status_code=502,
            detail=(
                f"Chatbot AI error {response.status_code} "
                f"for model {model}: {provider_detail[:300]}"
            ),
        )

    try:
        data = response.json()
        parts = data["candidates"][0]["content"]["parts"]
        answer = "".join(part.get("text", "") for part in parts).strip()
    except (ValueError, KeyError, IndexError, TypeError):
        answer = ""

    if not answer:
        raise HTTPException(
            status_code=502,
            detail="Chatbot AI gave an empty answer. Please try again.",
        )

    return {"answer": answer, "source": "ai"}
