from fastapi import FastAPI
from loguru import logger
import os

from backend.app.clients.ollama_client import OllamaClient
from backend.app.clients.bedrock_client import BedrockClient
from backend.app.services.llm_router import LLMRouter
from backend.app.services.prompt_service import PromptService
from backend.app.schemas.prompt_schemas import PromptRequest, PromptResponse, Provider

from fastapi import HTTPException
from backend.app.core.exceptions import (
    LLMConnectionError,
    ProviderNotSupportedError,
)

from dotenv import load_dotenv

load_dotenv()

app = FastAPI()


# --- Initialize dependencies (simple version for now) ---
ollama_client = OllamaClient(base_url=os.getenv("OLLAMA_BASE_URL"))
bedrock_client = BedrockClient(base_url=os.getenv("BEDROCK_BASE_URL"))

router = LLMRouter(
    {
        Provider.OLLAMA: ollama_client,
        Provider.BEDROCK: bedrock_client,
    }
)

prompt_service = PromptService(router)


# --- Endpoint ---
@app.post("/infer", response_model=PromptResponse)
async def infer(request: PromptRequest):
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


# --- Shutdown (IMPORTANT for async clients) ---
@app.on_event("shutdown")
async def shutdown_event():
    await ollama_client.close()
    await bedrock_client.close()
