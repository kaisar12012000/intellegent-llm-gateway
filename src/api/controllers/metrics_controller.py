from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.db.repositories import (
    get_all_request_logs,
    get_cache_metrics,
    get_model_metrics
)
from src.db.connection import get_db
from src.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

@router.get("/metrics")
def get_metrics(db: Session = Depends(get_db)):
    """
    Returns summarized stats:
    - Token usage per model
    - Cost per model
    - Cache hit/miss ratios
    """
    try:
        request_logs = get_all_request_logs(db)
        cache_metrics = get_cache_metrics(db)
        model_metrics = get_model_metrics(db)

        total_requests = len(request_logs)
        total_cost = sum(r.estimated_cost_usd for r in request_logs if r.estimated_cost_usd)
        avg_latency = sum(r.latency_ms for r in request_logs if r.latency_ms) / total_requests if total_requests else 0
        cache_hits = sum(c.hits for c in cache_metrics)
        cache_misses = sum(c.misses for c in cache_metrics)

        return {
            "total_requests": total_requests,
            "total_cost_usd": round(total_cost, 4),
            "avg_latency_ms": round(avg_latency, 2),
            "cache_hit_ratio": round(cache_hits / (cache_hits + cache_misses), 3) if (cache_hits + cache_misses) > 0 else 0,
            "models": [m.model_name for m in model_metrics],
        }

    except Exception as e:
        logger.error(f"[METRICS_CONTROLLER] {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
