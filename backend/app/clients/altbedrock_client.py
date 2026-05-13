import httpx
from typing import Dict, Any, Optional, List
from loguru import logger
import asyncio
import fire


class AltBedrockClient:
    def __init__(self, base_url: str):
        # Example: http://localhost:8001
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
        format: Optional[str] = None,  # 👈 add this
    ) -> Dict[str, Any]:

        payload: Dict[str, Any] = {
            "prompt": prompt,
            "model_id": model,
            "temperature": temperature,
            "max_tokens": max_new_tokens,
        }

        logger.debug(f"Temperature set at {temperature}")

        # ignore it for now
        if format:
            logger.debug(f"Format '{format}' ignored for Bedrock")

        # Optional system prompt → convert to messages format if needed later
        if system:
            payload["messages"] = [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ]
            payload.pop("prompt", None)
        

        # ---- NOW: multimodal support ----
        if images:
            logger.debug(f"{len(images)} images passed")
            payload["images"] = images
        # -----------------------------------

        logger.debug(f"Constructed payload: {list(payload.keys())}")
        logger.info(f"Sending payload to AltBedrock API: {list(payload.keys())}")

        try:
            response = await self.client.post("/infer", json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"AltBedrock request failed: {e}")
            raise

    async def close(self):
        await self.client.aclose()


class AltBedrockCLI:
    def __init__(self, base_url: str = "http://localhost:8001"):
        self.client = AltBedrockClient(base_url=base_url)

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
    fire.Fire(AltBedrockCLI)
