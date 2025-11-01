"""
hash_utils.py
--------------
Provides helper utilities for generating consistent hashes
for caching and deduplication of prompts.
"""

import hashlib
import json

def generate_prompt_hash(prompt: str, model_name: str, params: dict = None) -> str:
    """
    Generate a deterministic SHA256 hash for a given prompt, model, and optional params.
    Ensures cache keys remain stable across environments.
    """
    params = params or {}
    base_string = json.dumps(
        {"prompt": prompt, "model": model_name, "params": params},
        sort_keys=True
    )
    return hashlib.sha256(base_string.encode("utf-8")).hexdigest()
