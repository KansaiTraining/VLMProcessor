import httpx
from typing import Dict, Any, Optional, List
from loguru import logger
import asyncio
import fire

from backend.app.core.exceptions import (
    LLMConnectionError,
    LLMResponseError,
)


class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=60.0)

    async def send_prompt(
        self,
        model: str,
        prompt: str,
        images: Optional[List[str]] = None,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_new_tokens: int = 2048,
    ) -> Dict[str, Any]:
        payload = {
            "model": model,
            "prompt": prompt,
            "options": {
                "temperature": temperature,
                # "num_predict": max_new_tokens,  # enable if needed
            },
            "stream": False,
        }

        if system and system.strip():
            logger.debug(f"System prompt passed {system}")
            payload["system"] = system

        if images:
            logger.debug(f"{len(images)} images have been passed")
            clean_images = []
            for img in images:
                if img.startswith("data:image"):
                    _, b64data = img.split(",", 1)
                    clean_images.append(b64data)
                else:
                    clean_images.append(img)
            payload["images"] = clean_images

        logger.info(f"Sending payload to Ollama: {list(payload.keys())}")

        try:
            response = await self.client.post("/api/generate", json=payload)
            response.raise_for_status()
        except httpx.HTTPError as e:
            logger.error(f"Ollama request failed: {e}")
            raise LLMConnectionError("Ollama request failed") from e
        try:
            data = response.json()
        except ValueError as e:
            logger.error("Invalid JSON response from Ollama")
            raise LLMResponseError("Invalid response from Ollama") from e
        
        if "response" not in data: # and "output" not in data:
            logger.error(f"Ollama response missing 'response' field: {data}")
            raise LLMResponseError("Unexpected response format from Ollama")
        return data

    async def close(self):
        await self.client.aclose()


class OllamaCLI:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.client = OllamaClient(base_url=base_url)

    def send_prompt(
        self,
        model: str,
        prompt: str,
        images: Optional[List[str]] = None,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_new_tokens: int = 2048,
    ):
        async def _run():
            result = await self.client.send_prompt(
                model=model,
                prompt=prompt,
                images=images,
                system=system,
                temperature=temperature,
                max_new_tokens=max_new_tokens,
            )
            await self.client.close()
            return {
                "response": result["response"],
                "model": result["model"],
                "eval_count": result.get("eval_count"),
            }
            return result  # if we want the whole thing

        return asyncio.run(_run())


if __name__ == "__main__":
    fire.Fire(OllamaCLI)
