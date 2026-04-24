from fastapi import Depends, FastAPI, Request
from contextlib import asynccontextmanager
from loguru import logger
import os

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


app = FastAPI(title="VLM Processor API", lifespan=lifespan)


# # --- Initialize dependencies (simple version for now) ---
# ollama_client = OllamaClient(base_url=os.getenv("OLLAMA_BASE_URL"))
# bedrock_client = BedrockClient(base_url=os.getenv("BEDROCK_BASE_URL"))

# router = LLMRouter(
#     {
#         Provider.OLLAMA: ollama_client,
#         Provider.BEDROCK: bedrock_client,
#     }
# )

## prompt_service = PromptService(router)
# @app.post("/infer")
# async def infer(request: Request):
#     body = await request.json()
#     logger.debug(f"RAW BODY: {body}")

# --- Endpoint ---
@app.post("/infer", response_model=PromptResponse)
async def infer(
    request: PromptRequest, prompt_service: PromptService = Depends(get_prompt_service)
):
    logger.debug(f"Request.images = {request.images}")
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


# @app.post("/infer", response_model=PromptResponse)
# async def infer(request: PromptRequest, http_request: Request):
#     service: PromptService = http_request.app.state.prompt_service

#     return await service.handle_prompt(request)

# # --- Shutdown (IMPORTANT for async clients) ---
# @app.on_event("shutdown")
# async def shutdown_event():
#     await ollama_client.close()
#     await bedrock_client.close()
