from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, RecommendationResponse, AnalyticsSummary
from app.recommender.engine import generate_recommendation, get_analytics_state

router = APIRouter()


@router.post("/chat", response_model=RecommendationResponse)
def chat(request: ChatRequest):
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="message must not be empty")
    return generate_recommendation(request.message.strip())


@router.get("/analytics", response_model=AnalyticsSummary)
def analytics():
    state = get_analytics_state()
    most_recommended = sorted(
        state["product_counts"].items(), key=lambda x: x[1], reverse=True
    )[:5]
    top_domains = sorted(
        state["domain_counts"].items(), key=lambda x: x[1], reverse=True
    )[:5]
    scores = state["retrieval_scores"]
    latencies = state["latencies"]

    return AnalyticsSummary(
        queries_processed=state["queries_processed"],
        most_recommended_products=[{"name": k, "count": v} for k, v in most_recommended],
        top_domains=[{"name": k, "count": v} for k, v in top_domains],
        average_retrieval_score=round(sum(scores) / len(scores), 3) if scores else 0.0,
        average_latency_ms=round(sum(latencies) / len(latencies), 2) if latencies else 0.0,
    )
