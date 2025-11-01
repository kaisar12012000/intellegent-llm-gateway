"""
cache_manager.py
----------------
Handles caching of LLM responses and maintains cache metrics.
Supports Redis (preferred) or in-memory fallback.

This version uses the CacheMetricsRepository APIs:
- record_cache_hit(db, prompt_hash)
- record_cache_miss(db, prompt_hash)
"""

import os
import json
import time
from datetime import datetime
from redis import Redis
from typing import Optional

from src.utils.logger import get_logger
from src.db.repositories import CacheMetricsRepository
from src.db.connection import SessionLocal

logger = get_logger(__name__)


class CacheManager:
    def __init__(self):
        self.use_redis = os.getenv("USE_REDIS", "false").lower() == "true"
        self.cache_ttl = int(os.getenv("CACHE_TTL", 3600))  # seconds; default 1 hour
        # Redis configuration
        if self.use_redis:
            self.client = Redis(
                host=os.getenv("REDIS_HOST", "localhost"),
                port=int(os.getenv("REDIS_PORT", 6379)),
                db=0,
                decode_responses=True,
            )
        else:
            # simple in-memory dict fallback for local dev / tests
            self.client = {}

        logger.info(f"CacheManager initialized (use_redis={self.use_redis})")

    def _record_hit(self, prompt_hash: str):
        """Record a cache hit using the repository (creates its own DB session)."""
        try:
            with SessionLocal() as db:
                CacheMetricsRepository.record_cache_hit(db, prompt_hash)
        except Exception as e:
            logger.exception(f"Failed to record cache hit for {prompt_hash}: {e}")

    def _record_miss(self, prompt_hash: str):
        """Record a cache miss using the repository (creates its own DB session)."""
        try:
            with SessionLocal() as db:
                CacheMetricsRepository.record_cache_miss(db, prompt_hash)
        except Exception as e:
            logger.exception(f"Failed to record cache miss for {prompt_hash}: {e}")

    def get(self, key: str) -> Optional[dict]:
        """
        Try to get cached value for `key`.
        Returns parsed JSON dict if present, else None.
        Also records hit/miss via repository.
        """
        try:
            if self.use_redis:
                raw = self.client.get(key)
            else:
                raw = self.client.get(key)

            if raw is not None:
                # cache hit
                try:
                    data = json.loads(raw)
                except Exception:
                    # If stored as non-json, return raw string
                    data = raw
                logger.debug(f"Cache HIT for key={key}")
                self._record_hit(key)
                return data

            # cache miss
            logger.debug(f"Cache MISS for key={key}")
            self._record_miss(key)
            return None

        except Exception as e:
            logger.exception(f"Cache GET error for key={key}: {e}")
            # Fallback: treat as miss
            try:
                self._record_miss(key)
            except Exception:
                pass
            return None

    def set(self, key: str, value: dict, ttl: Optional[int] = None):
        """
        Store a JSON-serializable `value` under `key`.
        If ttl provided, use that, else use configured TTL.
        """
        try:
            data = json.dumps(value)
            effective_ttl = ttl if ttl is not None else self.cache_ttl

            if self.use_redis:
                # setex expects seconds
                self.client.setex(key, effective_ttl, data)
            else:
                # in-memory store: we don't auto-expire, but keep value
                self.client[key] = data
            logger.debug(f"Cache SET for key={key} (ttl={effective_ttl}s)")
        except Exception as e:
            logger.exception(f"Cache SET error for key={key}: {e}")

    def delete(self, key: str):
        """Remove a key from cache (helper)."""
        try:
            if self.use_redis:
                self.client.delete(key)
            else:
                self.client.pop(key, None)
            logger.debug(f"Cache DELETE for key={key}")
        except Exception as e:
            logger.exception(f"Cache DELETE error for key={key}: {e}")
