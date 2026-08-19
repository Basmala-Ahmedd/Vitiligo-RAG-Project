import os
import json
from typing import Generator

from dotenv import load_dotenv
from groq import Groq


# ============================================================
# Load Environment Variables Robustly
# ============================================================

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
DOTENV_PATH = os.path.join(ROOT_DIR, ".env")

if os.path.exists(DOTENV_PATH):
    load_dotenv(DOTENV_PATH)
else:
    load_dotenv()


# ============================================================
# System Prompts (Updated to strictly block citations & duplication)
# ============================================================

SYSTEM_PROMPTS = {
    "clinical": """You are an expert Vitiligo Clinical Decision Support Assistant.
Provide concise, highly accurate medical guidance strictly grounded in the provided Evidence Context.

Strict Rules:
1. NO CITATIONS: Do NOT include any source names, page numbers, or citation brackets in your response text.
2. PROFESSIONAL ARABIC: If responding in Arabic, use professional, precise clinical dermatology terminology (e.g., use "بروتوكول منع الانتكاس" or "خطط الحفاظ على النتائج" instead of literal awkward translations like "صيانة").
3. NO DUPLICATION: Never repeat words, phrases, or sentences. Clean bullet points only.""",

    "patient": """أنت مساعد طبي توعوي ومطمئن لمريض البهاق. 
- ممنوع كتابة أي مراجع أو أسماء ملفات أو صفحات نهائياً.
- استخدم مصطلحات طبية عربية طبيعية وواضحة للمريض (مثل: الحفاظ على لون الجلد ومنع رجوع البقع، بدلاً من الترجمات الحرفية).
- ممنوع تكرار أي كلمات أو جمل نهائياً."""
}




# ============================================================
# Available Groq Generation Models
# ============================================================

CANDIDATE_MODELS = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3.6-27b",
]


# ============================================================
# Create Groq Client
# ============================================================

def create_groq_client() -> Groq:
    """Initializes the Groq client from environment variable."""
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not configured in the environment or .env file. "
            "Please ensure GROQ_API_KEY is set."
        )

    return Groq(api_key=api_key)


# ============================================================
# Build Evidence Context
# ============================================================

def build_context(evidence_docs: list) -> str:
    """Formats retrieved evidence chunks into a clean context string."""
    context_parts = []

    for idx, doc in enumerate(evidence_docs, 1):
        source = doc.get("source", "Medical Guideline")
        page = doc.get("page", 1)
        text = doc.get("text", "").strip()

        context_parts.append(
            f"--- Evidence Chunk {idx} [Source: {source} | Page: {page}] ---\n"
            f"{text}"
        )

    return "\n\n".join(context_parts)


# ============================================================
# Generate RAG Stream
# ============================================================

def generate_rag_stream(
    query: str,
    mode: str = "clinical",
    evidence_docs: list = None
) -> Generator[str, None, None]:
    """
    Streams the grounded clinical RAG response via SSE events.
    Yields citations event first, followed by token events, ending with [DONE].
    """
    evidence_docs = evidence_docs or []

    # 1. Send citations event first (kept for background logging/frontend metadata if needed)
    yield (
        "data: "
        + json.dumps(
            {
                "type": "citations",
                "payload": evidence_docs
            },
            ensure_ascii=False
        )
        + "\n\n"
    )

    # 2. Check if evidence is empty
    if not evidence_docs:
        from retriever import is_arabic
        is_ar = is_arabic(query)
        msg = (
            "الأدلة المسترجعة لا تحتوي على معلومات كافية للإجابة عن هذا السؤال."
            if is_ar else
            "No relevant medical evidence was retrieved to answer this question."
        )
        yield (
            "data: "
            + json.dumps(
                {
                    "type": "token",
                    "payload": msg
                },
                ensure_ascii=False
            )
            + "\n\n"
        )
        yield "data: [DONE]\n\n"
        return

    # 3. Create Groq Client
    try:
        client = create_groq_client()
    except Exception as e:
        err_msg = f"Groq configuration error: {str(e)}"
        print(f"[Groq CONFIG ERROR] {err_msg}")
        yield (
            "data: "
            + json.dumps(
                {
                    "type": "token",
                    "payload": err_msg
                },
                ensure_ascii=False
            )
            + "\n\n"
        )
        yield "data: [DONE]\n\n"
        return

    # 4. Build Context & Prompts (Updated instructions to suppress citations)
    context_str = build_context(evidence_docs)
    system_prompt = SYSTEM_PROMPTS.get(mode, SYSTEM_PROMPTS["clinical"])

    user_prompt = f"""### Retreived Evidence Context:
{context_str}

### User Question:
{query}

### Instructions:
Generate the response strictly according to your system prompt instructions.
Answer in the same language as the User Question.
Ground every clinical claim strictly in the Evidence Context and DO NOT include any source names, page numbers, or citation brackets in the output.
If the evidence does not address any aspect of the question, state that clearly without guessing."""

    # 5. Connect to Groq with Fallback Hierarchy
    stream = None
    last_error = None
    selected_model = None

    for model_candidate in CANDIDATE_MODELS:
        try:
            print(f"[Groq] Connecting to model: {model_candidate}")
            stream = client.chat.completions.create(
                model=model_candidate,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                stream=True
            )
            selected_model = model_candidate
            print(f"[Groq] Successfully connected to: {selected_model}")
            break
        except Exception as e:
            last_error = e
            print(f"[Groq Warning] Failed with {model_candidate}: {str(e)}")
            continue

    # 6. Check if all models failed
    if stream is None:
        error_message = (
            f"Unable to generate response. All candidate Groq models failed.\n"
            f"Details: {str(last_error)}"
        )
        print(f"[Groq FATAL] {error_message}")
        yield (
            "data: "
            + json.dumps(
                {
                    "type": "token",
                    "payload": error_message
                },
                ensure_ascii=False
            )
            + "\n\n"
        )
        yield "data: [DONE]\n\n"
        return

    # 7. Stream Response Tokens
    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            token = getattr(delta, "content", None)
            if token:
                yield (
                    "data: "
                    + json.dumps(
                        {
                            "type": "token",
                            "payload": token
                        },
                        ensure_ascii=False
                    )
                    + "\n\n"
                )

        yield "data: [DONE]\n\n"

    except Exception as e:
        error_message = f"Error during response streaming: {str(e)}"
        print(f"[Groq STREAM ERROR] {error_message}")
        yield (
            "data: "
            + json.dumps(
                {
                    "type": "token",
                    "payload": error_message
                },
                ensure_ascii=False
            )
            + "\n\n"
        )
        yield "data: [DONE]\n\n"