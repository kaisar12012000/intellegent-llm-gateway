from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Boolean, Float, Text,
    ForeignKey, TIMESTAMP, UniqueConstraint
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


# -------------------------------
# USERS TABLE
# -------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)  # Store a hashed password (bcrypt)
    api_key = Column(String, unique=True, nullable=False)
    owner_name = Column(String)
    rate_limit_per_min = Column(Integer, default=60)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow)

    # Relationship
    llm_requests = relationship("LLMRequestLog", back_populates="user", cascade="all, delete")

    def __repr__(self):
        return f"<User(email={self.email}, active={self.is_active})>"


# -------------------------------
# MODEL METRICS TABLE
# -------------------------------
class ModelMetrics(Base):
    __tablename__ = "model_metrics"

    id = Column(Integer, primary_key=True)
    model_name = Column(String, nullable=False)
    provider = Column(String, nullable=False)
    cost_per_1k_input = Column(Float)
    cost_per_1k_output = Column(Float)
    avg_latency_ms = Column(Integer)

    def __repr__(self):
        return f"<ModelMetrics(model={self.model_name}, provider={self.provider})>"


# -------------------------------
# CACHE METRICS TABLE
# -------------------------------
class CacheMetrics(Base):
    __tablename__ = "cache_metrics"

    id = Column(Integer, primary_key=True)
    prompt_hash = Column(String, unique=True, nullable=False)
    hits = Column(Integer, default=0)
    misses = Column(Integer, default=0)
    last_accessed = Column(TIMESTAMP, default=datetime.utcnow)

    def __repr__(self):
        return f"<CacheMetrics(hash={self.prompt_hash}, hits={self.hits}, misses={self.misses})>"


# -------------------------------
# LLM REQUEST LOG TABLE
# -------------------------------
class LLMRequestLog(Base):
    __tablename__ = "llm_request_log"

    id = Column(Integer, primary_key=True)
    api_key_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    prompt_hash = Column(String)
    model_name = Column(String)
    token_used = Column(Integer)
    estimated_cost_usd = Column(Float)
    latency_ms = Column(Integer)
    cached = Column(Boolean, default=False)
    status = Column(String, default="success")
    error_message = Column(Text)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="llm_requests")

    def __repr__(self):
        return f"<LLMRequestLog(model={self.model_name}, cost={self.estimated_cost_usd}, status={self.status})>"
