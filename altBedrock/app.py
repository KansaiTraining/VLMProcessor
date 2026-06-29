from __future__ import annotations

import os
import asyncio
import mimetypes
import base64
from pathlib import Path
from typing import Optional, List, Dict, Any

import boto3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from loguru import logger

from botocore.exceptions import ClientError
import traceback

# ===== Config =====
KEY_FILE = Path(__file__).parent / "BEDROCK_KEY"
REGION = "ap-northeast-1"
DEFAULT_MODEL_ID = "apac.anthropic.claude-sonnet-4-20250514-v1:0"

# ===== FastAPI App =====
app = FastAPI(title="Bedrock Proxy API (Multimodal)")


# ===== Request Schema =====
class Message(BaseModel):
    role: str
    content: str


class InferenceRequest(BaseModel):
    prompt: Optional[str] = None
    messages: Optional[List[Message]] = None
    images: Optional[List[str]] = None  # 👈 NEW
    model_id: Optional[str] = DEFAULT_MODEL_ID
    temperature: float = 0.3
    max_tokens: int = 512

# Models with strict schema that do not accept temperature
no_temp_models = [
        'jp.anthropic.claude-opus-4-7',
        # 'other-strict-model-id'
    ]


# ===== Helpers =====
def load_api_key(path: Path) -> str:
    key = path.read_text().strip()
    if not key:
        raise ValueError(f"Empty key file: {path}")
    return key


def create_client():
    os.environ["AWS_BEARER_TOKEN_BEDROCK"] = load_api_key(KEY_FILE)
    return boto3.client("bedrock-runtime", region_name=REGION)


def build_image_block(img: str) -> Dict[str, Any]:
    """
    Accepts:
    - base64 string
    - file path
    - data URL
    Returns Bedrock-compatible image block
    """

    # Case 1: data URL
    if img.startswith("data:image"):
        header, b64data = img.split(",", 1)
        mime = header.split(";")[0].split(":")[1]
        fmt = mime.split("/")[-1]

        return {
            "image": {
                "format": fmt,
                "source": {"bytes": base64.b64decode(b64data)},
            }
        }

    # Case 2: file path
    path = Path(img)
    if path.exists():
        mime, _ = mimetypes.guess_type(path)
        if not mime or not mime.startswith("image/"):
            raise ValueError(f"Unsupported image type: {img}")

        fmt = mime.split("/")[-1]

        return {
            "image": {
                "format": fmt,
                "source": {"bytes": path.read_bytes()},
            }
        }

    # Case 3: assume raw base64
    try:
        decoded = base64.b64decode(img)
        return {
            "image": {
                "format": "png",  # fallback
                "source": {"bytes": decoded},
            }
        }
    except Exception:
        raise ValueError(f"Invalid image input: {img[:50]}")


def call_bedrock_sync(payload: InferenceRequest):
    client = create_client()

    # ---- Build content ----
    content: List[Dict[str, Any]] = []

    if payload.prompt:
        content.append({"text": payload.prompt})

    # Add images if present
    if payload.images:
        for img in payload.images:
            content.append(build_image_block(img))

    # ---- Build messages ----
    if payload.messages:
        messages = [
            {"role": m.role, "content": [{"text": m.content}]}
            for m in payload.messages
        ]
    elif content:
        messages = [{"role": "user", "content": content}]
    else:
        raise ValueError("Either 'prompt' or 'messages' must be provided")


    logger.debug(f"Images received in proxy: {len(payload.images) if payload.images else 0}")

    inference_config = {
        "maxTokens": payload.max_tokens,
    }
    

    if payload.model_id in no_temp_models:
        logger.warning(f"Model {payload.model_id} does not accept temperature. Ignoring it")
    else:
        inference_config["temperature"]= payload.temperature

    logger.info(f"Calling model: {payload.model_id}")
    logger.info(f"Images: {len(payload.images) if payload.images else 0}")
    logger.info(f"Max tokens: {payload.max_tokens}")

    try:
        response = client.converse(
            modelId=payload.model_id,
            messages=messages,
            inferenceConfig=inference_config,
        )

    except ClientError as e:
        logger.error("=== BEDROCK CLIENT ERROR ===")
        logger.error(e.response)
        raise

    except Exception:
        logger.error("=== UNEXPECTED ERROR ===")
        logger.error(traceback.format_exc())
        raise

    return {
        "text": response["output"]["message"]["content"][0]["text"],
        "usage": response.get("usage", {}),
        "model_id": payload.model_id,
    }


# ===== Endpoint =====
@app.post("/infer")
async def infer(request: InferenceRequest):
    try:
        result = await asyncio.to_thread(call_bedrock_sync, request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))