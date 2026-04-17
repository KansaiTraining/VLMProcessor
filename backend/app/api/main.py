from fastapi import FastAPI
from loguru import logger
import os

from backend.app.clients.ollama_client import OllamaClient
from backend.app.clients.bedrock_client import BedrockClient
from backend.app.services.llm_router import LLMRouter
from backend.app.services.prompt_service import PromptService
from backend.app.schemas.prompt_schemas import PromptRequest, PromptResponse, Provider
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

    response = await prompt_service.handle_prompt(request)
    logger.success(f"Final response: {response}")

    return response


# --- Shutdown (IMPORTANT for async clients) ---
@app.on_event("shutdown")
async def shutdown_event():
    await ollama_client.close()
    await bedrock_client.close()
