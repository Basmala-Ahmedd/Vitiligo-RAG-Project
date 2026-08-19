import os
import re
import hashlib
from typing import List, Dict, Any, Tuple
import chromadb
from chromadb.utils import embedding_functions


# ============================================================
# Paths
# ============================================================

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
CHROMA_DIR = os.path.join(CURRENT_DIR, "chroma_db")


# ============================================================
# ChromaDB Client & Embedding Model
# ============================================================

client = chromadb.PersistentClient(path=CHROMA_DIR)

embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="BAAI/bge-small-en-v1.5"
)

collection = client.get_or_create_collection(
    name="vitiligo_knowledge",
    embedding_function=embed_fn
)


# ============================================================
# Language Detection
# ============================================================

def is_arabic(text: str) -> bool:
    """Check if the text contains Arabic characters."""
    return any('\u0600' <= char <= '\u06FF' for char in text)


# ============================================================
# Deterministic Arabic to English Medical Concept Mapping
# ============================================================

ARABIC_CLINICAL_LEXICON = [
    # Topic / Anatomical
    (r"بهاق|البهاق", "vitiligo"),
    (r"الوجه|بالوجه|في الوجه|وجه", "facial face"),
    (r"أطفال|الأطفال|طفل", "pediatric children"),
    (r"الجسم|عام|منتشر|كامل الجسم", "generalized widespread vitiligo"),
    (r"قطعي|القطعي", "segmental vitiligo"),
    (r"غير قطعي|الغير قطعي", "non-segmental vitiligo"),
    
    # Treatment Lines & Strategies
    (r"العلاج الأول|الخط الأول|العلاج الأساسي|علاج أولي|خط أول|خط العلاج الأول", "first-line topical treatment"),
    (r"العلاج الوقائي|الوقائي|بروتوكول وقائي|بروتوكول العلاج الوقائي|تجنب الانتكاس|منع الانتكاس|المحافظة|الحفاظ", "maintenance therapy protocol relapse prevention twice weekly"),
    (r"تثبيت|استقرار|النشط|انتشار|تطور سريع|متطور", "disease stabilization active progressive vitiligo oral corticosteroids"),
    (r"إعادة التصبغ|تصبغ|استعادة اللون", "repigmentation"),
    
    # Modalities & Medications
    (r"موضعي|الموضعي|كريم|مرهم", "topical corticosteroid calcineurin inhibitor"),
    (r"تاكروليمس|بروتوبيك", "tacrolimus 0.1% ointment"),
    (r"بيميكروليموس|إليديل", "pimecrolimus cream"),
    (r"روكسوليتينيب|أوبزيلورا", "ruxolitinib 1.5% cream Opzelura"),
    (r"ستيرويد|كورتيزون|كورتيكوستيرويد", "potent topical corticosteroids"),
    (r"ضوئي|علاج ضوئي|العلاج الضوئي|أشعة فوق بنفسجية|ناروباند", "narrowband UVB phototherapy NB-UVB targeted excimer"),
    (r"جراحة|زراعة خلايا|ترقيع", "surgical interventions grafting"),
    
    # Guidance / Parameters
    (r"إرشادات|الإرشادات|الدلائل الإرشادية|توصيات|التوصيات", "BAD European worldwide consensus guidelines recommendations"),
    (r"جرعة|جرعات|طريقة الاستخدام|بروتوكول", "dosing frequency application protocol"),
    (r"سلامة|أمان|آثار جانبية|أعراض جانبية|مخاطر", "safety adverse events precautions"),
    (r"موانع الاستعمال|تحذيرات", "contraindications warnings"),
    (r"مدة العلاج|المدة", "treatment duration"),
]


def map_arabic_to_english_queries(query: str) -> List[str]:
    """
    Deterministically maps an Arabic medical query to 1-3 targeted English search queries.
    """
    matched_concepts = []
    has_facial = bool(re.search(r"الوجه|بالوجه|في الوجه|وجه", query))
    has_first_line = bool(re.search(r"العلاج الأول|الخط الأول|العلاج الأساسي|علاج أولي|خط أول|خط العلاج الأول", query))
    has_maintenance = bool(re.search(r"العلاج الوقائي|الوقائي|بروتوكول وقائي|بروتوكول العلاج الوقائي|تجنب الانتكاس|منع الانتكاس|المحافظة|الحفاظ", query))
    has_guidelines = bool(re.search(r"إرشادات|الإرشادات|الدلائل الإرشادية|توصيات|التوصيات", query))
    has_active = bool(re.search(r"تثبيت|استقرار|النشط|انتشار|تطور سريع|متطور", query))
    has_ruxolitinib = bool(re.search(r"روكسوليتينيب|أوبزيلورا", query))
    has_phototherapy = bool(re.search(r"ضوئي|علاج ضوئي|العلاج الضوئي|أشعة فوق بنفسجية|ناروباند", query))

    sub_queries = []

    # Compound Case: First-line + Maintenance
    if has_first_line and has_maintenance:
        if has_facial:
            sub_queries.append("recommended first-line topical treatment for facial vitiligo calcineurin inhibitors corticosteroids")
            sub_queries.append("facial vitiligo maintenance treatment relapse prevention protocol tacrolimus twice weekly")
        else:
            sub_queries.append("first-line treatment for vitiligo topical corticosteroids calcineurin inhibitors")
            sub_queries.append("vitiligo maintenance therapy protocol relapse prevention")
        if has_guidelines:
            sub_queries.append("BAD and international European expert consensus guidelines vitiligo management recommendations")
        return sub_queries

    # Specific cases
    if has_first_line:
        if has_facial:
            sub_queries.append("first-line topical treatment for facial vitiligo calcineurin inhibitors corticosteroids")
        else:
            sub_queries.append("first-line treatment for vitiligo guidelines")

    if has_maintenance:
        sub_queries.append("vitiligo maintenance therapy protocol relapse prevention tacrolimus twice weekly")

    if has_active:
        sub_queries.append("rapidly progressive active vitiligo stabilization systemic steroids")

    if has_ruxolitinib:
        sub_queries.append("ruxolitinib 1.5% cream Opzelura dosing efficacy safety vitiligo")

    if has_phototherapy:
        sub_queries.append("phototherapy narrowband NB-UVB vitiligo treatment protocol duration")

    # If no specific patterns matched, translate keywords
    if not sub_queries:
        english_terms = []
        for pattern, replacement in ARABIC_CLINICAL_LEXICON:
            if re.search(pattern, query):
                english_terms.append(replacement)
        if english_terms:
            combined = " ".join(english_terms)
            sub_queries.append(combined)
        else:
            # Fallback default clinical vitiligo search
            sub_queries.append(f"vitiligo {query}")

    return sub_queries


# ============================================================
# Deterministic English Query Decomposition
# ============================================================

def decompose_english_query(query: str) -> List[str]:
    """
    Deterministically decomposes compound English queries into focused sub-queries.
    """
    sub_queries = []
    q_lower = query.lower()

    # Check for compound conjunctions & facets
    has_conjunction = any(w in q_lower for w in [" and ", " as well as ", " along with ", " plus ", " & "])
    has_first_line = any(w in q_lower for w in ["first-line", "first line", "initial treatment", "primary therapy", "topical first-line"])
    has_maintenance = any(w in q_lower for w in ["maintenance", "relapse", "recurrence", "relapse prevention", "preventing relapse", "prevent flare"])
    has_facial = any(w in q_lower for w in ["facial", "face", "head and neck"])
    has_guidelines = any(w in q_lower for w in ["bad", "guidelines", "international guidelines", "consensus", "expert recommendations", "european"])
    has_stabilization = any(w in q_lower for w in ["active", "progressive", "rapidly progressive", "stabilization", "spreading"])
    has_ruxolitinib = any(w in q_lower for w in ["ruxolitinib", "opzelura", "jak inhibitor"])
    has_phototherapy = any(w in q_lower for w in ["phototherapy", "nb-uvb", "narrowband", "excimer", "laser", "light therapy", "puva"])
    has_dosing = any(w in q_lower for w in ["dosing", "dose", "how to use", "application frequency", "safety", "adverse"])

    # 1. Compound Query: First-line + Maintenance (with or without guidelines/facial)
    if has_first_line and has_maintenance:
        if has_facial:
            sub_queries.append("recommended first-line topical treatment for facial vitiligo calcineurin inhibitors corticosteroids")
            sub_queries.append("facial vitiligo maintenance treatment relapse prevention protocol tacrolimus twice weekly")
        else:
            sub_queries.append("first-line treatment for vitiligo topical therapies")
            sub_queries.append("vitiligo maintenance treatment relapse prevention protocol")
        
        if has_guidelines:
            sub_queries.append("BAD and international European consensus guidelines vitiligo management recommendations")
        
        # Also include the original query
        sub_queries.append(query)
        return sub_queries

    # 2. Compound Query: Treatment + Guidelines
    if (has_first_line or has_facial) and has_guidelines:
        sub_queries.append("first-line treatment for facial vitiligo topical calcineurin inhibitors")
        sub_queries.append("BAD British Association of Dermatologists and international vitiligo management guidelines")
        sub_queries.append(query)
        return sub_queries

    # 3. Compound Query: Ruxolitinib / Opzelura + Dosing / Safety
    if has_ruxolitinib:
        sub_queries.append("ruxolitinib 1.5% cream Opzelura dosing application frequency")
        sub_queries.append("ruxolitinib Opzelura safety profile adverse events warnings precautions")
        sub_queries.append(query)
        return sub_queries

    # 4. Compound Query: Active / Progressive + Stabilization
    if has_stabilization:
        sub_queries.append("stabilization strategies active rapidly progressive vitiligo oral steroids corticosteroids")
        sub_queries.append("assessment of disease activity vitiligo management guidelines")
        sub_queries.append(query)
        return sub_queries

    # 5. Compound Query: Phototherapy + Protocol / Duration / Maintenance
    if has_phototherapy:
        sub_queries.append("narrowband UVB NB-UVB phototherapy treatment protocol duration frequency vitiligo")
        if has_maintenance:
            sub_queries.append("maintenance phototherapy irradiation vitiligo recommendations")
        sub_queries.append(query)
        return sub_queries

    # 6. Clause splitting by conjunction if compound and > 6 words
    if has_conjunction and len(query.split()) > 6:
        # Split on conjunctions
        parts = re.split(r"\s+(?:and|as well as|along with|plus|with)\s+", query, flags=re.IGNORECASE)
        for part in parts:
            part_clean = part.strip()
            if len(part_clean) > 4:
                # Add vitiligo keyword if missing
                if "vitiligo" not in part_clean.lower():
                    part_clean = f"vitiligo {part_clean}"
                sub_queries.append(part_clean)
        sub_queries.append(query)
        return sub_queries

    # Single intent query
    return [query]


# ============================================================
# Query Expansion & Routing Orchestrator
# ============================================================

def generate_retrieval_queries(query: str) -> Tuple[List[str], str]:
    """
    Analyzes the user query and generates targeted search queries.
    Returns: (list_of_search_queries, detected_language)
    """
    clean_q = query.strip()
    if is_arabic(clean_q):
        lang = "arabic"
        queries = map_arabic_to_english_queries(clean_q)
    else:
        lang = "english"
        queries = decompose_english_query(clean_q)

    # Ensure uniqueness while preserving order
    seen = set()
    unique_queries = []
    for q in queries:
        q_norm = q.strip().lower()
        if q_norm and q_norm not in seen:
            seen.add(q_norm)
            unique_queries.append(q.strip())

    return unique_queries, lang


# ============================================================
# Retrieve Evidence with Multi-Query RRF Fusion
# ============================================================

def retrieve_evidence(
    query: str,
    top_k: int = 6
) -> List[Dict[str, Any]]:
    """
    Retrieves evidence from ChromaDB using deterministic multi-query decomposition,
    multi-pass retrieval, Reciprocal Rank Fusion (RRF), deduplication, and ranking.
    """
    try:
        search_queries, detected_lang = generate_retrieval_queries(query)
        
        print(f"\n{'='*70}")
        print(f"[Retriever] Original Query: {query}")
        print(f"[Retriever] Detected Language: {detected_lang.upper()}")
        print(f"[Retriever] Decomposed Search Queries ({len(search_queries)}):")
        for idx, sq in enumerate(search_queries, 1):
            print(f"  {idx}. {sq}")
        print(f"{'-'*70}")

        # Multi-pass retrieval
        # Store chunks keyed by content fingerprint to deduplicate
        candidates: Dict[str, Dict[str, Any]] = {}
        rrf_k = 60  # Standard RRF constant

        for q_idx, search_q in enumerate(search_queries):
            # Query ChromaDB per sub-query
            # Fetch up to max(top_k, 5) per sub-query for rich coverage
            sub_k = max(top_k, 5)
            results = collection.query(
                query_texts=[search_q],
                n_results=sub_k
            )

            if not results:
                continue

            documents = results.get("documents", [[]])
            metadatas = results.get("metadatas", [[]])
            distances = results.get("distances", [[]])

            if not documents or not documents[0]:
                continue

            docs = documents[0]
            metas = metadatas[0] if metadatas and metadatas[0] else [{} for _ in docs]
            dists = distances[0] if distances and distances[0] else [None for _ in docs]

            print(f"[Retriever] Sub-query {q_idx+1} retrieved {len(docs)} chunks:")

            for rank, (doc, meta, distance) in enumerate(zip(docs, metas, dists), 1):
                meta = meta or {}
                source = meta.get("source", "Medical Guideline")
                page = meta.get("page", 1)
                
                # Fingerprint based on source, page, and first 120 chars
                text_clean = " ".join(doc.split())
                doc_hash = hashlib.md5(f"{source}_{page}_{text_clean[:120]}".encode("utf-8")).hexdigest()

                # RRF score addition
                rrf_score = 1.0 / (rrf_k + rank)

                if doc_hash not in candidates:
                    candidates[doc_hash] = {
                        "doc_id": doc_hash,
                        "text": doc,
                        "source": source,
                        "page": int(page),
                        "best_distance": distance if distance is not None else 999.0,
                        "rrf_score": rrf_score,
                        "matched_queries": [search_q],
                        "ranks": [rank]
                    }
                else:
                    candidates[doc_hash]["rrf_score"] += rrf_score
                    candidates[doc_hash]["matched_queries"].append(search_q)
                    candidates[doc_hash]["ranks"].append(rank)
                    if distance is not None and distance < candidates[doc_hash]["best_distance"]:
                        candidates[doc_hash]["best_distance"] = distance

                dist_str = f"{distance:.4f}" if distance is not None else "N/A"
                print(f"    - Rank {rank} | Source: {source} | Page: {page} | Dist: {dist_str}")

        if not candidates:
            print("[Retriever] No candidate chunks retrieved.")
            return []

        # Balanced Multi-Facet Evidence Selection:
        # 1. Guarantee top chunks from each subquery are represented
        selected_ids = set()
        facet_selected = []

        # Round-robin pick from each subquery until top_k or 2 per subquery
        for pick_round in range(2):
            for q_idx, search_q in enumerate(search_queries):
                if len(facet_selected) >= top_k:
                    break
                sub_candidates = [
                    c for c in candidates.values() 
                    if search_q in c["matched_queries"] and c["doc_id"] not in selected_ids
                ]
                sub_candidates.sort(key=lambda x: x["best_distance"])
                if sub_candidates:
                    chosen = sub_candidates[0]
                    selected_ids.add(chosen["doc_id"])
                    facet_selected.append(chosen)

        # 2. Fill remaining slots up to top_k with highest RRF / best distance candidates
        sorted_remaining = sorted(
            [c for c in candidates.values() if c["doc_id"] not in selected_ids],
            key=lambda item: (-item["rrf_score"], item["best_distance"])
        )

        for c in sorted_remaining:
            if len(facet_selected) < top_k:
                selected_ids.add(c["doc_id"])
                facet_selected.append(c)

        # Final evidence list
        final_evidence = []
        for item in facet_selected:
            final_evidence.append({
                "text": item["text"],
                "source": item["source"],
                "page": item["page"],
                "distance": item["best_distance"],
                "rrf_score": item["rrf_score"],
                "match_count": len(item["matched_queries"])
            })

        print(f"\n[Retriever] Selected Top {len(final_evidence)} Fused & Deduplicated Chunks:")
        for idx, item in enumerate(final_evidence, 1):
            print(
                f"  {idx}. {item['source']} "
                f"| Page: {item['page']} "
                f"| Best Distance: {item['distance']:.4f} "
                f"| RRF Score: {item['rrf_score']:.4f} "
                f"| Matched Subqueries: {item['match_count']}"
            )
        print(f"{'='*70}\n")

        return final_evidence

    except Exception as e:
        print(f"[!] Retrieval error: {e}")
        import traceback
        traceback.print_exc()
        return []
