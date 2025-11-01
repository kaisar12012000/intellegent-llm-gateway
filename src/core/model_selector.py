"""
model_selector.py
-----------------
Selects the best available model for smart_ask endpoint.
Uses cost and latency tradeoffs.
"""

from src.db.repositories import ModelMetricsRepository
from src.utils.logger import get_logger
from src.db.connection import SessionLocal

logger = get_logger(__name__)

class ModelSelector:
    def __init__(self):
        self.repo = ModelMetricsRepository()
        self.db = SessionLocal()

    def choose_best_model(self, input_text: str, priority: str = "balanced"):
        """
        Chooses model based on priority:
          - 'cost': cheapest available
          - 'latency': lowest latency
          - 'balanced': tradeoff between cost and latency
        """
        models = self.repo.list_all(self.db)
        if not models:
            raise RuntimeError("No models available in metrics database")

        if priority == "cost":
            chosen = min(models, key=lambda m: m.cost_per_1k_input + m.cost_per_1k_output)
        elif priority == "latency":
            chosen = min(models, key=lambda m: m.avg_latency_ms)
        else:  # balanced
            chosen = min(models, key=lambda m: 0.7 * (m.cost_per_1k_input + m.cost_per_1k_output) + 0.3 * (m.avg_latency_ms / 1000))

        logger.info(f"Selected model={chosen.model_name} (provider={chosen.provider}) for priority={priority}")
        return chosen
