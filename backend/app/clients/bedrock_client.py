import httpx
from typing import Dict, Any, Optional, List
from loguru import logger
import asyncio
import fire

from backend.app.core.exceptions import (
    LLMConnectionError,
    LLMResponseError,
)


class BedrockClient:
    def __init__(self, base_url: str):
        # Example: https://eXXXXXg.execute-api.us-east-1.amazonaws.com
        self.base_url = base_url.rstrip("/")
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
            "query": prompt,  # Our API expects "query" instead of "prompt"
            "temperature": temperature,
            # future-proof fields
            "model": model,
            "system": system,
            "max_new_tokens": max_new_tokens,
        }

        # For now our API expects single image
        if images:
            logger.debug(f"{len(images)} images passed")
            payload["image"] = images[0]

        logger.info(f"Sending payload to Bedrock API: {list(payload.keys())}")

        try:
            response = await self.client.post("/infer", json=payload)
            response.raise_for_status()
        except httpx.HTTPError as e:
            logger.error(f"Bedrock request failed: {e}")
            raise LLMConnectionError("Bedrock request failed") from e
        try:
            data = response.json()
        except ValueError as e:
            logger.error("Invalid JSON response from Bedrock API")
            raise LLMResponseError("Invalid response from Bedrock") from e

        if "response" not in data:
            logger.error(f"Unexpected response format from Bedrock API: {data}")
            raise LLMResponseError("Unexpected response format from Bedrock")

        return data

    async def close(self):
        await self.client.aclose()


class BedrockCLI:
    def __init__(self, base_url: str):
        self.client = BedrockClient(base_url=base_url)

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
            try:
                result = await self.client.send_prompt(
                    model=model,
                    prompt=prompt,
                    images=images,
                    system=system,
                    temperature=temperature,
                    max_new_tokens=max_new_tokens,
                )
                return result
            finally:
                await self.client.close()

        return asyncio.run(_run())


if __name__ == "__main__":
    fire.Fire(BedrockCLI)
