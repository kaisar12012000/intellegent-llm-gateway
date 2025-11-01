"""
repositories.py
----------------
Handles database CRUD operations for:
- User
- ModelMetrics
- CacheMetrics
- LLMRequestLog
"""

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql import func
from datetime import datetime
from typing import List, Optional
from .models import User, ModelMetrics, CacheMetrics, LLMRequestLog
from ..utils.logger import get_logger

logger = get_logger(__name__)


# ---------------------- USER REPOSITORY ---------------------- #

class UserRepository:
    @staticmethod
    def create_user(db: Session, email: str, password: str, api_key: str,
                    owner_name: str, rate_limit_per_min: int = 60,
                    is_active: bool = True) -> User:
        try:
            user = User(
                email=email,
                password=password,
                api_key=api_key,
                owner_name=owner_name,
                rate_limit_per_min=rate_limit_per_min,
                is_active=is_active,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error creating user: {e}")
            raise

    @staticmethod
    def get_user_by_api_key(db: Session, api_key: str) -> Optional[User]:
        return db.query(User).filter(User.api_key == api_key).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def list_users(db: Session) -> List[User]:
        return db.query(User).all()

    @staticmethod
    def update_user_rate_limit(db: Session, api_key: str, new_limit: int):
        user = db.query(User).filter(User.api_key == api_key).first()
        if user:
            user.rate_limit_per_min = new_limit
            user.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(user)
        return user


# ---------------------- MODEL METRICS REPOSITORY ---------------------- #

class ModelMetricsRepository:
    @staticmethod
    def upsert_model_metrics(db: Session, model_name: str, provider: str,
                             cost_per_1k_input: float, cost_per_1k_output: float,
                             avg_latency_ms: int):
        try:
            existing = db.query(ModelMetrics).filter(
                ModelMetrics.model_name == model_name,
                ModelMetrics.provider == provider
            ).first()
            if existing:
                existing.cost_per_1k_input = cost_per_1k_input
                existing.cost_per_1k_output = cost_per_1k_output
                existing.avg_latency_ms = avg_latency_ms
            else:
                existing = ModelMetrics(
                    model_name=model_name,
                    provider=provider,
                    cost_per_1k_input=cost_per_1k_input,
                    cost_per_1k_output=cost_per_1k_output,
                    avg_latency_ms=avg_latency_ms
                )
                db.add(existing)
            db.commit()
            db.refresh(existing)
            return existing
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error in upsert_model_metrics: {e}")
            raise

    @staticmethod
    def get_model_metrics(db: Session, model_name: str) -> Optional[ModelMetrics]:
        return db.query(ModelMetrics).filter(ModelMetrics.model_name == model_name).first()

    @staticmethod
    def list_all(db: Session) -> List[ModelMetrics]:
        return db.query(ModelMetrics).all()


# ---------------------- CACHE METRICS REPOSITORY ---------------------- #

class CacheMetricsRepository:
    @staticmethod
    def record_cache_hit(db: Session, prompt_hash: str):
        entry = db.query(CacheMetrics).filter(CacheMetrics.prompt_hash == prompt_hash).first()
        if entry:
            entry.hits += 1
            entry.last_accessed = datetime.utcnow()
        else:
            entry = CacheMetrics(prompt_hash=prompt_hash, hits=1, misses=0, last_accessed=datetime.utcnow())
            db.add(entry)
        db.commit()
        return entry

    @staticmethod
    def record_cache_miss(db: Session, prompt_hash: str):
        entry = db.query(CacheMetrics).filter(CacheMetrics.prompt_hash == prompt_hash).first()
        if entry:
            entry.misses += 1
            entry.last_accessed = datetime.utcnow()
        else:
            entry = CacheMetrics(prompt_hash=prompt_hash, hits=0, misses=1, last_accessed=datetime.utcnow())
            db.add(entry)
        db.commit()
        return entry

    @staticmethod
    def get_cache_metrics(db: Session, prompt_hash: str) -> Optional[CacheMetrics]:
        return db.query(CacheMetrics).filter(CacheMetrics.prompt_hash == prompt_hash).first()


# ---------------------- LLM REQUEST LOG REPOSITORY ---------------------- #

class LLMRequestLogRepository:
    @staticmethod
    def log_request(db: Session, api_key_id: int, prompt_hash: str,
                    model_name: str, token_used: int, estimated_cost_usd: float,
                    latency_ms: int, cached: bool, status: str,
                    error_message: Optional[str] = None):
        try:
            log_entry = LLMRequestLog(
                api_key_id=api_key_id,
                prompt_hash=prompt_hash,
                model_name=model_name,
                token_used=token_used,
                estimated_cost_usd=estimated_cost_usd,
                latency_ms=latency_ms,
                cached=cached,
                status=status,
                error_message=error_message,
                created_at=datetime.utcnow()
            )
            db.add(log_entry)
            db.commit()
            return log_entry
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error logging LLM request: {e}")
            raise

    @staticmethod
    def get_recent_requests(db: Session, api_key_id: int, limit: int = 20) -> List[LLMRequestLog]:
        return (
            db.query(LLMRequestLog)
            .filter(LLMRequestLog.api_key_id == api_key_id)
            .order_by(LLMRequestLog.created_at.desc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_total_cost_for_user(db: Session, api_key_id: int) -> float:
        total = (
            db.query(LLMRequestLog)
            .filter(LLMRequestLog.api_key_id == api_key_id)
            .with_entities(
                func.sum(LLMRequestLog.estimated_cost_usd)
            )
            .scalar()
        )
        return total or 0.0
