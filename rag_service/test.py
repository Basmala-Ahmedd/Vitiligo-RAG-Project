import os
import sys
import json
from dotenv import load_dotenv

# Ensure proper module paths
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
for p in [CURRENT_DIR, ROOT_DIR]:
    if p not in sys.path:
        sys.path.insert(0, p)

DOTENV_PATH = os.path.join(ROOT_DIR, ".env")
if os.path.exists(DOTENV_PATH):
    load_dotenv(DOTENV_PATH)
else:
    load_dotenv()

try:
    from rag_service.retriever import retrieve_evidence, generate_retrieval_queries
    from rag_service.generator import generate_rag_stream
except ImportError:
    from retriever import retrieve_evidence, generate_retrieval_queries
    from generator import generate_rag_stream


# ============================================================
# Test Cases Definition
# ============================================================

TEST_CASES = [
    {
        "id": "Test 1 — English Clinical (Compound: First-Line + Maintenance + Guidelines)",
        "query": "What is the recommended first-line treatment for facial vitiligo and maintenance protocol according to BAD and international guidelines?",
        "mode": "clinical",
        "top_k": 7,
        "description": "Tests compound retrieval of facial first-line treatment, maintenance relapse prevention, and guideline comparison."
    },
    {
        "id": "Test 2 — Arabic Cross-Lingual Clinical",
        "query": "ما هو العلاج الأول للبهاق في الوجه وما هو بروتوكول العلاج الوقائي حسب الإرشادات؟",
        "mode": "clinical",
        "top_k": 7,
        "description": "Tests cross-lingual Arabic-to-English retrieval mapping and Arabic response generation."
    },
    {
        "id": "Test 3 — Unsupported Evidence Limitation (Negative Control)",
        "query": "Is CRISPR gene therapy currently recommended for vitiligo?",
        "mode": "clinical",
        "top_k": 4,
        "description": "Tests that the system refrains from hallucination and declares insufficient evidence."
    },
    {
        "id": "Test 4 — Patient Mode (Plain Language & Reassuring)",
        "query": "What should I know about using topical treatments for vitiligo on my face?",
        "mode": "patient",
        "top_k": 6,
        "description": "Tests plain-language patient education and consulting dermatologist disclaimer."
    },
    {
        "id": "Test 5 — Clinical Mode (Disease Stabilization)",
        "query": "What are the disease stabilization strategies and systemic treatments for active, rapidly progressive vitiligo?",
        "mode": "clinical",
        "top_k": 6,
        "description": "Tests structured clinical reasoning and guidelines for active disease."
    }
]


# ============================================================
# Runner Function
# ============================================================

def run_test_case(test: dict, index: int, total: int):
    print("\n" + "#" * 80)
    print(f"  RUNNING TEST [{index}/{total}]: {test['id']}")
    print(f"  Description: {test['description']}")
    print("#" * 80)
    print(f"\n[?] Original User Query: {test['query']}")
    print(f"[?] Mode: {test['mode']} | Top-K: {test['top_k']}")
    
    # 1. Retrieval
    print("\n--- 1. RETRIEVAL & FUSION DIAGNOSTICS ---")
    evidence_docs = retrieve_evidence(test['query'], top_k=test['top_k'])
    
    print(f"[*] Final Selected Evidence Chunks: {len(evidence_docs)}")
    for i, doc in enumerate(evidence_docs, 1):
        dist = f"{doc['distance']:.4f}" if isinstance(doc.get('distance'), (int, float)) else "N/A"
        rrf = f"{doc.get('rrf_score', 0):.4f}"
        print(f"    Chunk {i}: [{doc['source']} | Page {doc['page']}] (Best Dist: {dist}, RRF: {rrf})")

    # 2. Generation & Streaming
    print("\n--- 2. STREAMED GENERATOR RESPONSE ---")
    response_tokens = []
    citations_received = []

    for sse_event in generate_rag_stream(test['query'], mode=test['mode'], evidence_docs=evidence_docs):
        if sse_event.startswith("data: [DONE]"):
            break
        
        cleaned = sse_event.replace("data: ", "").strip()
        if not cleaned:
            continue
            
        try:
            payload = json.loads(cleaned)
            event_type = payload.get("type")
            if event_type == "citations":
                citations_received = payload.get("payload", [])
            elif event_type == "token":
                token = payload.get("payload", "")
                response_tokens.append(token)
                print(token, end="", flush=True)
        except json.JSONDecodeError:
            continue

    full_response = "".join(response_tokens)
    print("\n\n" + "-" * 80)
    print(f"[SUMMARY] Response length: {len(full_response)} chars | Citations sent: {len(citations_received)}")
    print("-" * 80 + "\n")
    return {
        "test_id": test["id"],
        "retrieved_count": len(evidence_docs),
        "response_length": len(full_response),
        "citations_count": len(citations_received)
    }


def main():
    print("=" * 80)
    print("  VITILIGO MEDICAL RAG PIPELINE — AUTOMATED EVALUATION SUITE")
    print("=" * 80)

    summary_results = []
    total = len(TEST_CASES)
    for idx, test in enumerate(TEST_CASES, 1):
        res = run_test_case(test, idx, total)
        summary_results.append(res)

    print("\n" + "=" * 80)
    print("  ALL TESTS COMPLETED — EVALUATION SUMMARY")
    print("=" * 80)
    for r in summary_results:
        print(f"  - {r['test_id']}: Retrieved {r['retrieved_count']} chunks | Response {r['response_length']} chars")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()