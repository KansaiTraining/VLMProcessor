import httpx
from typing import Dict, Any, Optional, List, Union
from loguru import logger
import asyncio
import fire
import json
import base64
from pathlib import Path

def is_base64(s: str) -> bool:
    try:
        base64.b64decode(s, validate=True)
        return True
    except Exception:
        return False

    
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
        format: Optional[Union[str, Dict[str, Any]]] = None,  # 👈 NEW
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
        logger.debug(f"Temperature set at {temperature}")
        logger.debug(type(images))
        # 👇 NEW: format handling
        if format:
            logger.debug(f"Using format: {format}")
            payload["format"] = format

        if system and system.strip():
            logger.debug(f"System prompt passed {system}")
            payload["system"] = system

        if images:
            logger.debug(f"{len(images)} images have been passed")
            clean_images = []

            for img in images:
                # Case 1: data URL (Gradio / browser)
                if isinstance(img, str) and img.startswith("data:image"):
                    _, b64data = img.split(",", 1)
                    clean_images.append(b64data)

                # Case 2: file path → convert to base64
                elif isinstance(img, str) and Path(img).exists() and Path(img).is_file():
                    try:
                        encoded = base64.b64encode(Path(img).read_bytes()).decode("utf-8")
                        clean_images.append(encoded)
                        logger.debug(f"Encoded image from path: {img}")
                    except Exception as e:
                        logger.error(f"Failed to read image {img}: {e}")
                        continue

                # Case 3: assume already base64
                else:
                    if is_base64(img):
                        clean_images.append(img)
                    else:
                        logger.warning(f"Image input is not valid base64 or file path: {img}")
                        continue

            payload["images"] = clean_images

        logger.info(f"Sending payload to Ollama: {list(payload.keys())}")

        try:
            response = await self.client.post("/api/generate", json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"Ollama request failed: {e}")
            raise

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
        format: Optional[str] = None,  # 👈 NEW (string from CLI)
    ):
        async def _run():
            parsed_format: Optional[Union[str, Dict[str, Any]]] = None

            # 👇 Handle format input
            if format:
                if format == "json":
                    parsed_format = "json"
                else:
                    try:
                        parsed_format = json.loads(format)  # assume schema JSON string
                    except json.JSONDecodeError:
                        raise ValueError(
                            "Format must be 'json' or a valid JSON schema string"
                        )
                    
            result = await self.client.send_prompt(
                model=model,
                prompt=prompt,
                images=images,
                system=system,
                temperature=temperature,
                max_new_tokens=max_new_tokens,
                format=parsed_format,  # 👈 pass it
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
