import time
import requests
import os
from src.utils.logger import get_logger

logger = get_logger(__name__)

class OllamaAdapter:
    def __init__(self):
        self.base_url = os.getenv("OLLAMA_API_URL", "http://localhost:11434")

    def generate(self, prompt: str, model_name: str = "llama3", max_tokens: int = 500, temperature: float = 0.7):
        start_time = time.time()
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model_name,
                    "prompt": prompt,
                    "options": {"temperature": temperature, "num_predict": max_tokens}
                },
                timeout=60
            )
            response.raise_for_status()
            data = response.json()

            latency_ms = (time.time() - start_time) * 1000
            output_text = data.get("response", "")

            usage = {
                "input_tokens": len(prompt.split()),   # rough estimation
                "output_tokens": len(output_text.split())
            }

            return {
                "text": output_text,
                "model_name": model_name,
                "usage": usage,
                "latency_ms": latency_ms
            }

        except requests.exceptions.RequestException as e:
            logger.error(f"[OllamaAdapter] Network Error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"[OllamaAdapter] Error: {str(e)}")
            raise
