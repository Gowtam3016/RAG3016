"""
Recommendation Engine.

Combines query analysis + reranked retrieval into the final multimodal
recommendation payload (primary recs, alternatives, comparison table,
evidence references).
"""
import time
from collections import defaultdict
from typing import List

from app.models.schemas import (
    RecommendationResponse, ProductRecommendation, ComparisonTable, RetrievedChunk
)
from app.rag.query_rewriting import analyze_query
from app.rag.retrieval import retrieve, rerank
from app.core.config import settings


def _confidence(chunk: RetrievedChunk, matched_features: List[str], total_features: int) -> float:
    feature_ratio = len(matched_features) / max(total_features, 1)
    return round(min(0.5 * chunk.score + 0.5 * feature_ratio, 0.99), 2)


def _build_recommendation(chunk: RetrievedChunk, required_features: List[str], customer_requirement: str) -> ProductRecommendation:
    # naive feature matching: which required features appear in the chunk text
    text_lower = chunk.text.lower()
    matched = [f for f in required_features if any(tok in text_lower for tok in f.split())]
    if not matched:
        matched = required_features[:2]

    if not settings.USE_MOCK_LLM:
        from app.rag.llm import generate_reasoning
        reasoning = generate_reasoning(customer_requirement, chunk.metadata.product_name, chunk.text)
    else:
        reasoning = (
            f"{chunk.metadata.product_name} matches based on retrieved documentation "
            f"({chunk.metadata.document_type.value.replace('_', ' ')}) covering: "
            f"{', '.join(matched) if matched else 'general fit with stated requirements'}."
        )

    return ProductRecommendation(
        product_name=chunk.metadata.product_name,
        category=chunk.metadata.product_category,
        image_url=f"https://placeholder.images/{chunk.metadata.product_name.replace(' ', '_')}.png",
        description=chunk.text[:220].rsplit(" ", 1)[0] + "...",
        confidence_score=_confidence(chunk, matched, max(len(required_features), 1)),
        reasoning=reasoning,
        matched_features=matched,
        documentation_links=[chunk.metadata.url],
    )


def _build_comparison_table(recs: List[ProductRecommendation]) -> ComparisonTable:
    all_features = sorted({f for r in recs for f in r.matched_features})
    table = {}
    for r in recs:
        table[r.product_name] = {
            "Category": r.category.value,
            "Confidence": f"{int(r.confidence_score * 100)}%",
            **{f: ("✓" if f in r.matched_features else "—") for f in all_features},
        }
    return ComparisonTable(features=["Category", "Confidence"] + all_features, products=table)


# simple in-memory analytics store (swap for a real DB/metrics backend)
_analytics_state = {
    "queries_processed": 0,
    "product_counts": defaultdict(int),
    "domain_counts": defaultdict(int),
    "retrieval_scores": [],
    "latencies": [],
}


def generate_recommendation(customer_requirement: str) -> RecommendationResponse:
    start = time.perf_counter()

    query_analysis = analyze_query(customer_requirement)
    retrieved = retrieve(customer_requirement, top_k=settings.RETRIEVAL_TOP_K)
    top_chunks = rerank(retrieved, customer_requirement, top_k=settings.RERANK_TOP_K)

    if not top_chunks:
        latency_ms = (time.perf_counter() - start) * 1000
        return RecommendationResponse(
            customer_requirement=customer_requirement,
            summary="No matching products found in the current knowledge snapshot. "
                    "Try rephrasing with more specific technical requirements.",
            query_analysis=query_analysis,
            recommended_products=[],
            alternative_products=[],
            comparison_table=None,
            references=[],
            snapshot_date=settings.CURRENT_SNAPSHOT_DATE,
            latency_ms=round(latency_ms, 2),
        )

    recs = [_build_recommendation(c, query_analysis.required_features, customer_requirement) for c in top_chunks]
    recs.sort(key=lambda r: r.confidence_score, reverse=True)

    primary = recs[:1] if recs else []
    # actually: return top product(s) as primary, rest as alternatives, max 3 alternatives
    primary = [recs[0]] if recs else []
    alternatives = recs[1:4]

    comparison = _build_comparison_table(([primary[0]] if primary else []) + alternatives) if recs else None

    summary = (
        f"Based on your requirement, we recommend the {primary[0].product_name} "
        f"({int(primary[0].confidence_score * 100)}% match)." if primary else
        "No strong match found."
    )

    # update analytics
    _analytics_state["queries_processed"] += 1
    for r in recs:
        _analytics_state["product_counts"][r.product_name] += 1
    if query_analysis.industry_domain:
        _analytics_state["domain_counts"][query_analysis.industry_domain] += 1
    _analytics_state["retrieval_scores"].extend([c.score for c in top_chunks])

    latency_ms = (time.perf_counter() - start) * 1000
    _analytics_state["latencies"].append(latency_ms)

    return RecommendationResponse(
        customer_requirement=customer_requirement,
        summary=summary,
        query_analysis=query_analysis,
        recommended_products=primary,
        alternative_products=alternatives,
        comparison_table=comparison,
        references=top_chunks,
        snapshot_date=settings.CURRENT_SNAPSHOT_DATE,
        latency_ms=round(latency_ms, 2),
    )


def get_analytics_state():
    return _analytics_state
