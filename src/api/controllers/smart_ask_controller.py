from fastapi import APIRouter, Request, HTTPException, Depends
from sqlalchemy.orm import Session
from src.core.orchestrator import Orchestrator
# from src.db.connection import get_db
from src.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

@router.post("/smart-ask")
async def smart_ask(request: Request):
    """
    Accepts: { "prompt": "..." }
    Orchestrator automatically selects best model using cost & latency heuristics.
    """
    try:
        payload = await request.json()
        prompt = payload.get("prompt")

        if not prompt:
            raise HTTPException(status_code=400, detail="'prompt' is required.")

        orchestrator = Orchestrator()
        result = await orchestrator.handle_request(prompt=prompt, smart=True)

        return {
            "status": "success",
            "model": result["model_name"],
            "response": result["text"],
            "usage": result["usage"],
            "latency_ms": result["latency_ms"],
            "cached": result.get("cached", False),
            "estimated_cost_usd": result.get("estimated_cost_usd")
        }

    except Exception as e:
        logger.error(f"[SMART_ASK_CONTROLLER] {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
