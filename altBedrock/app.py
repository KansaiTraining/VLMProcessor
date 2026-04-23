from __future__ import annotations

import os
import asyncio
from pathlib import Path
from typing import Optional, List

import boto3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# ===== Config =====
KEY_FILE = Path(__file__).parent / "BEDROCK_KEY"
REGION = "ap-northeast-1"
DEFAULT_MODEL_ID = "apac.anthropic.claude-sonnet-4-20250514-v1:0"

# ===== FastAPI App =====
app = FastAPI(title="Bedrock Proxy API")


# ===== Request Schema =====
class Message(BaseModel):
    role: str
    content: str


class InferenceRequest(BaseModel):
    prompt: Optional[str] = None
    messages: Optional[List[Message]] = None
    model_id: Optional[str] = DEFAULT_MODEL_ID
    temperature: float = 0.3
    max_tokens: int = 512


# ===== Helpers =====
def load_api_key(path: Path) -> str:
    key = path.read_text().strip()
    if not key:
        raise ValueError(f"Empty key file: {path}")
    return key


def create_client():
    os.environ["AWS_BEARER_TOKEN_BEDROCK"] = load_api_key(KEY_FILE)
    return boto3.client("bedrock-runtime", region_name=REGION)


def call_bedrock_sync(payload: InferenceRequest):
    client = create_client()

    # Build messages
    if payload.messages:
        messages = [
            {"role": m.role, "content": [{"text": m.content}]} for m in payload.messages
        ]
    elif payload.prompt:
        messages = [{"role": "user", "content": [{"text": payload.prompt}]}]
    else:
        raise ValueError("Either 'prompt' or 'messages' must be provided")

    response = client.converse(
        modelId=payload.model_id,
        messages=messages,
        inferenceConfig={
            "maxTokens": payload.max_tokens,
            "temperature": payload.temperature,
        },
    )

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
