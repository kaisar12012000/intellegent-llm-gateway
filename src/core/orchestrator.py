"""
orchestrator.py
---------------
Central brain that orchestrates requests:
1. Checks cache
2. Invokes correct model adapter
3. Logs cost, latency, and usage
"""

import time
from datetime import datetime
from src.core.cache_manager import CacheManager
from src.core.cost_intellegence import CostIntelligence
from src.core.model_selector import ModelSelector
from src.db.repositories import LLMRequestLogRepository
from src.utils.hash_utils import generate_prompt_hash
from src.utils.logger import get_logger
from src.adapters.openai_adapter import OpenAIAdapter
from src.adapters.anthropic_adapter import AnthropicAdapter
from src.adapters.gemini_adapter import GeminiAdapter
from src.db.connection import SessionLocal

logger = get_logger(__name__)

class Orchestrator:
    def __init__(self):
        self.cache = CacheManager()
        self.cost = CostIntelligence()
        self.selector = ModelSelector()
        self.llm_log_repo = LLMRequestLogRepository()

        # adapter map
        self.adapters = {
            "openai": OpenAIAdapter(),
            "anthropic": AnthropicAdapter(),
            "gemini": GeminiAdapter(),
        }

    async def handle_request(self, api_key_id, prompt, model_name, provider, smart=False):
        start_time = time.time()
        prompt_hash = generate_prompt_hash(prompt, model_name)
        db = SessionLocal()

        # 1️. Check cache
        cached_response = self.cache.get(prompt_hash)
        if cached_response:
            logger.info(f"Cache HIT for model={model_name}")
            latency = int((time.time() - start_time) * 1000)
            self.llm_log_repo.log_request(db, api_key_id, prompt_hash, model_name, 0, 0.0, latency, True, "success", None)
            return cached_response

        # 2️. Select model if smart
        if smart:
            chosen = self.selector.choose_best_model(prompt)
            model_name, provider = chosen.model_name, chosen.provider

        # 3️. Call LLM adapter
        adapter = self.adapters.get(provider)
        if not adapter:
            raise ValueError(f"No adapter for provider={provider}")

        try:
            response = await adapter.generate(prompt, model_name)
            latency = int((time.time() - start_time) * 1000)

            # 4️. Cost estimation
            cost_usd = self.cost.estimate_cost(model_name, provider, prompt, response)

            # 5️. Cache response
            self.cache.set(prompt_hash, response)

            # 6️. Log request
            self.llm_log_repo.log_request(
                api_key_id=api_key_id,
                prompt_hash=prompt_hash,
                model_name=model_name,
                token_used=len(prompt.split()),  # lightweight approximation
                estimated_cost_usd=cost_usd,
                latency_ms=latency,
                cached=False,
                status="success",
                error_message=None
            )

            return response

        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            self.llm_log_repo.log_request(
                api_key_id=api_key_id,
                prompt_hash=prompt_hash,
                model_name=model_name,
                token_used=0,
                estimated_cost_usd=0.0,
                latency_ms=0,
                cached=False,
                status="error",
                error_message=str(e)
            )
            raise e
