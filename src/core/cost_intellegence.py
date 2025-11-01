"""
cost_intelligence.py
--------------------
Responsible for calculating token usage and cost estimations.
Uses model metrics and lightweight token estimation.
"""

from src.db.repositories import ModelMetricsRepository
from src.utils.token_estimator import estimate_request_cost
from src.utils.logger import get_logger
from src.db.connection import SessionLocal

logger = get_logger(__name__)

class CostIntelligence:
    def __init__(self):
        self.metrics_repo = ModelMetricsRepository()

    def estimate_cost(self, model_name: str, provider: str, input_text: str, output_text: str) -> float:
        db = SessionLocal()
        metrics = self.metrics_repo.get_model_metrics(db, model_name)
        if not metrics:
            logger.warning(f"No cost metrics found for model={model_name}")
            return 0.0

        cost = estimate_request_cost(
            input_text=input_text,
            output_text=output_text,
            cost_per_1k_input=metrics.cost_per_1k_input,
            cost_per_1k_output=metrics.cost_per_1k_output
        )
        logger.debug(f"Estimated cost={cost} for model={model_name}")
        return cost
