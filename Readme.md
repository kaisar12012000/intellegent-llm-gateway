# LLM Gateway with Cost Intelligence

## Objective
A lightweight, multi-model LLM orchestration gateway that intelligently routes, caches, and monitors AI model usage — balancing cost, latency, and accuracy for efficient, production-grade AI applications.

## High-Level Overview
**This gateway acts as a middleware layer between clients and multiple LLM providers (OpenAI, Anthropic, Ollama, etc.).**

It offers:
1. A `/ask` endpoint for direct model queries. 
2. A `/smart-ask` endpoint for auto model selection based on cost and latency. 
3. A `/metrics` endpoint for real-time analytics and cost tracking.

All responses are cached, logged, and cost-monitored, allowing both cost intelligence and performance insight — critical for AI-heavy backend systems.

## Key Features
| **Feature**         | **Description**                                           |
|---------------------|-----------------------------------------------------------|
| Unified LLM Gateway | Single interface for multiple LLM providers               |
| Smart Routing       | Dynamically selects cheapest + fastest model              |
| Cost Intelligence | 	Tracks tokens, latency, and estimated spend              |
| Caching Layer | 	Redis-based deduplication and reuse of identical prompts |
| Authentication | 	API-key based access control                             |
| Rate Limiting | 	Redis-backed per-key request throttling                  |
| Metrics Dashboard | API	Summarized spend, latency, and cache efficiency       |
| Extensible Adapters | 	Easily plug in new models or providers                   |

## Low level architecture Diagram
![Arch_dia](resources/arch.png)

## Component Responsibilities
| Component             | Responsibility                                       |
| --------------------- | ---------------------------------------------------- |
| **API Gateway**       | Handles routes: `/ask`, `/smart-ask`, `/metrics`     |
| **Auth Middleware**   | Validates API keys before serving requests           |
| **Rate Limiter**      | Limits number of requests per user                   |
| **Orchestrator**      | Core logic: caching, routing, calling adapters       |
| **Cache Layer**       | Redis-based storage of past queries                  |
| **Adapters**          | Provider-specific logic (OpenAI, Anthropic, etc.)    |
| **Cost Intelligence** | Tracks token count, latency, and cost                |
| **Metrics API**       | Exposes performance & cost statistics                |
| **DB Layer**          | SQLite (local) or Postgres (prod) for usage tracking |

## Cost Intelligence Layer – Key Logic
Each LLM adapter returns:
```json
{
  "tokens_used": 563,
  "cost_usd": 0.00112,
  "latency_ms": 294,
  "response": "..."
}
```
The Cost Intelligence Service:
- Logs usage → DB (user_api_key, model, tokens, latency, cost)
- Aggregates spend per model per user
- Exposes /metrics API → returns cost summaries:
```json
{
  "total_cost_usd": 0.54,
  "most_used_model": "gpt-4o-mini",
  "avg_latency_ms": 310,
  "cache_hit_ratio": 0.41
}
```

## Smart Ask (Auto Model Selection) Logic
A simplified heuristic model selection:
```python
score = (cost_weight * normalized_cost) + (latency_weight * normalized_latency)
```
Models are compared on this score, and the lowest one is picked dynamically.

Example:
- If latency is critical → latency_weight = 0.7
- If cost is critical → cost_weight = 0.8
- This demonstrates agentic reasoning — the system “decides” what’s optimal.

## Entities & Data Points
#### 1. User / API Key Table
Stores user identification and authentication details.

| Field                | Type          | Description                            |
|----------------------| ------------- |----------------------------------------|
| `id`                 | INTEGER (PK)  | Auto-increment primary key             |
| `email`              | INTEGER (PK)  | Unique identifier for user             |
| `password`           | INTEGER (PK)  | Hashed password for user login         |
| `api_key`            | TEXT (unique) | Unique API key used for authentication |
| `owner_name`         | TEXT          | Optional user name or label            |
| `rate_limit_per_min` | INTEGER       | Allowed requests per minute            |
| `is_active`          | BOOLEAN       | Whether key is valid                   |
| `created_at`         | TIMESTAMP     | Creation date                          |
| `last_used_at`       | TIMESTAMP     | Last API call timestamp                |

*Purpose*: Enables authentication, rate limiting, and multi-user tracking.

#### 2. LLM Request Log Table
Logs every request made through the gateway.

| Field                | Type         | Description                                 |
| -------------------- | ------------ | ------------------------------------------- |
| `id`                 | INTEGER (PK) | Unique ID for each call                     |
| `api_key_id`         | INTEGER (FK) | Foreign key → `user.id`                     |
| `prompt_hash`        | TEXT         | Hash of prompt + model (for cache tracking) |
| `model_name`         | TEXT         | e.g., `gpt-4o-mini`, `claude-3-haiku`       |
| `tokens_used`        | INTEGER      | Total tokens consumed                       |
| `estimated_cost_usd` | REAL         | Cost for this call                          |
| `latency_ms`         | INTEGER      | Total round-trip latency                    |
| `cached`             | BOOLEAN      | Whether response came from cache            |
| `status`             | TEXT         | `success` or `error`                        |
| `error_message`      | TEXT         | Optional error text                         |
| `created_at`         | TIMESTAMP    | Request timestamp                           |

*Purpose*: Enables cost tracking, latency metrics, and analytics.

#### 3. Model Metrics Table
Predefine or dynamically update cost and latency data per model.

| Field                | Type         | Description                             |
| -------------------- | ------------ | --------------------------------------- |
| `id`                 | INTEGER (PK) | Auto-increment primary key              |
| `model_name`         | TEXT         | e.g., `gpt-3.5-turbo`, `claude-3-haiku` |
| `provider`           | TEXT         | e.g., `openai`, `anthropic`             |
| `cost_per_1k_input`  | REAL         | USD per 1K input tokens                 |
| `cost_per_1k_output` | REAL         | USD per 1K output tokens                |
| `avg_latency_ms`     | INTEGER      | Observed average latency                |
| `updated_at`         | TIMESTAMP    | When last updated                       |

*Purpose*: Helps Smart Ask logic make decisions based on real data.

#### 4. Cache Metrics Table

| Field           | Type         | Description               |
| --------------- | ------------ | ------------------------- |
| `id`            | INTEGER (PK) | Primary key               |
| `prompt_hash`   | TEXT         | Hash key used for caching |
| `hits`          | INTEGER      | How many times reused     |
| `misses`        | INTEGER      | How many times missed     |
| `last_accessed` | TIMESTAMP    | Last cache check time     |

*Purpose*: Enables /metrics API to show cache hit ratio.

## Entity relation diagram
![entity_relation_diagram](resources/erd.png)

## Tech Stack
| Layer               | Tool                                         |
| ------------------- | -------------------------------------------- |
| **API Framework**   | FastAPI                                      |
| **Database**        | SQLite (local), PostgreSQL (prod)            |
| **Cache**           | Redis                                        |
| **LLM Integration** | OpenAI, Anthropic, Ollama (via adapters)     |
| **Auth**            | API key middleware                           |
| **Deployment**      | Render / Railway / HuggingFace Spaces (free) |

