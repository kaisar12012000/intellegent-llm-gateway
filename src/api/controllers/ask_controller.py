from fastapi import APIRouter, Request, HTTPException, Depends
# from sqlalchemy.orm import Session
from src.core.orchestrator import Orchestrator
# from src.db.connection import SessionLocal
from src.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

@router.post("/ask")
async def ask(request: Request):
    """
    Accepts: { "prompt": "...", "model_name": "gpt-4o-mini" }
    Routes the request to Orchestrator.handle_request()
    """
    try:
        payload = await request.json()
        prompt = payload.get("prompt")
        model_name = payload.get("model_name")

        if not prompt or not model_name:
            raise HTTPException(status_code=400, detail="Both 'prompt' and 'model_name' are required.")

        orchestrator = Orchestrator()
        result = await orchestrator.handle_request(prompt=prompt, model_name=model_name)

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
        logger.error(f"[ASK_CONTROLLER] {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
