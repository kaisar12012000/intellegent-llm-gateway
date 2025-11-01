import time
import os
import openai
from src.utils.logger import get_logger

logger = get_logger(__name__)

class OpenAIAdapter:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        openai.api_key = self.api_key

    def generate(self, prompt: str, model_name: str = "gpt-4o-mini", max_tokens: int = 500, temperature: float = 0.7):
        start_time = time.time()
        try:
            response = openai.ChatCompletion.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
            )

            latency_ms = (time.time() - start_time) * 1000
            output_text = response.choices[0].message["content"]

            usage = {
                "input_tokens": response.usage["prompt_tokens"],
                "output_tokens": response.usage["completion_tokens"]
            }

            return {
                "text": output_text,
                "model_name": model_name,
                "usage": usage,
                "latency_ms": latency_ms
            }

        except Exception as e:
            logger.error(f"[OpenAIAdapter] Error: {str(e)}")
            raise
