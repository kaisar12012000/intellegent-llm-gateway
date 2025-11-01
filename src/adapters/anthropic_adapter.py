import time
import os
from anthropic import Anthropic, APIError
from src.utils.logger import get_logger

logger = get_logger(__name__)

class AnthropicAdapter:
    def __init__(self):
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def generate(self, prompt: str, model_name: str = "claude-3-haiku-20240307", max_tokens: int = 500, temperature: float = 0.7):
        start_time = time.time()
        try:
            response = self.client.messages.create(
                model=model_name,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}]
            )

            latency_ms = (time.time() - start_time) * 1000
            output_text = response.content[0].text

            usage = {
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens
            }

            return {
                "text": output_text,
                "model_name": model_name,
                "usage": usage,
                "latency_ms": latency_ms
            }

        except APIError as e:
            logger.error(f"[AnthropicAdapter] API Error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"[AnthropicAdapter] Error: {str(e)}")
            raise
