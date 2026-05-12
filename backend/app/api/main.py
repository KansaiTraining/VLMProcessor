from fastapi import Depends, FastAPI, Request, UploadFile, File, Form
from contextlib import asynccontextmanager
from loguru import logger
import os
import base64

from backend.app.clients.ollama_client import OllamaClient
from backend.app.clients.bedrock_client import BedrockClient
from backend.app.clients.altbedrock_client import AltBedrockClient
from backend.app.services.llm_router import LLMRouter
from backend.app.services.prompt_service import PromptService
from backend.app.schemas.prompt_schemas import PromptRequest, PromptResponse, Provider
from backend.app.core.model_registry import ModelRegistry

# from backend.app.core.exceptions import ModelNotSupportedError
from fastapi import HTTPException
from backend.app.core.exceptions import (
    LLMConnectionError,
    ProviderNotSupportedError,
)

from dotenv import load_dotenv

load_dotenv()

MAX_LEN = 80

def get_prompt_service(request: Request):
    return request.app.state.prompt_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting API")

    # --- Create clients ---
    ollama_client = OllamaClient(base_url=os.getenv("OLLAMA_BASE_URL"))
    bedrock_client = BedrockClient(base_url=os.getenv("BEDROCK_BASE_URL"))
    altbedrock_client = AltBedrockClient(
        base_url=os.getenv("ALTBEDROCK_BASE_URL", "http://localhost:8001")
    )

    # --- Router + service ---
    router = LLMRouter(
        {
            Provider.OLLAMA: ollama_client,
            Provider.BEDROCK: bedrock_client,
            Provider.ALTBEDROCK: altbedrock_client,
        },
        model_registry=ModelRegistry(config_path="backend/app/core/models.yaml"),
    )

    prompt_service = PromptService(router)

    # Store in app state (important!)
    app.state.prompt_service = prompt_service
    app.state.ollama_client = ollama_client
    app.state.bedrock_client = bedrock_client

    yield

    # --- Shutdown ---
    logger.info("Shutting down API")

    await ollama_client.close()
    await bedrock_client.close()
    await altbedrock_client.close()


app = FastAPI(title="VLM Processor API", lifespan=lifespan)


# --- Endpoint ---
@app.post("/infer", response_model=PromptResponse)
async def infer(
    request: PromptRequest, prompt_service: PromptService = Depends(get_prompt_service)
):
  

    preview_images = [
        img if len(img) <= MAX_LEN else img[:MAX_LEN] + "..."
        for img in request.images
    ]

    logger.debug(f"Request.images = {preview_images}")
    logger.info(f"Received request for provider={request.provider}")

    try:
        response = await prompt_service.handle_prompt(request)
    except ProviderNotSupportedError as e:
        logger.error(f"Provider not supported: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except LLMConnectionError as e:
        logger.error(f"LLM connection error: {e}")
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

    logger.success(f"Final response: {response}")

    return response


# -------------------------
# NEW: Frontend-friendly endpoint
# -------------------------
@app.post("/infer-file", response_model=PromptResponse)
async def infer_file(
    provider: Provider = Form(...),
    model: str = Form(...),
    prompt: str = Form(...),
    image_file: UploadFile = File(...),
    system: str = Form(None),
    temperature: float = Form(0.7),
    max_new_tokens: int = Form(2048),
    prompt_service: PromptService = Depends(get_prompt_service),
):
    logger.info(f"Received file upload for provider={provider}")

    try:
        # --- Read binary ---
        content = await image_file.read()

        # --- Get MIME type ---
        mime = image_file.content_type or "image/png"

        # --- Convert to data URL ---
        b64 = base64.b64encode(content).decode()
        data_url = f"data:{mime};base64,{b64}"

        # --- Reuse your schema ---
        request_obj = PromptRequest(
            provider=provider,
            model=model,
            prompt=prompt,
            images=[data_url],
            system=system,
            temperature=temperature,
            max_new_tokens=max_new_tokens,
        )

        # --- Reuse your pipeline ---
        response = await prompt_service.handle_prompt(request_obj)

    except ProviderNotSupportedError as e:
        logger.error(f"Provider not supported: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except LLMConnectionError as e:
        logger.error(f"LLM connection error: {e}")
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

    logger.success(f"Final response: {response}")
    return response



# ------------------------- 
# Health check 
# -------------------------
@app.get("/")
def root(): 
    return {"status": "ok", "message": "VLM Processor API is running"}