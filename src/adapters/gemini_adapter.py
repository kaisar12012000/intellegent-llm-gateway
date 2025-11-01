import os
import time
import google.generativeai as genai
from src.utils.logger import get_logger

logger = get_logger(__name__)

class GeminiAdapter:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        genai.configure(api_key=self.api_key)

    def generate(
        self,
        prompt: str,
        model_name: str = "gemini-1.5-flash",
        max_tokens: int = 500,
        temperature: float = 0.7
    ):
        start_time = time.time()
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(
                prompt,
                generation_config={
                    "temperature": temperature,
                    "max_output_tokens": max_tokens
                },
            )

            latency_ms = (time.time() - start_time) * 1000
            output_text = response.text.strip() if response.text else ""

            # Gemini does not always return explicit token usage, so we estimate
            usage = {
                "input_tokens": len(prompt.split()),
                "output_tokens": len(output_text.split())
            }

            return {
                "text": output_text,
                "model_name": model_name,
                "usage": usage,
                "latency_ms": latency_ms
            }

        except Exception as e:
            logger.error(f"[GeminiAdapter] Error: {str(e)}")
            raise
