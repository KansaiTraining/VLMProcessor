import asyncio
from loguru import logger
import os

from backend.app.clients.ollama_client import OllamaClient
from backend.app.clients.bedrock_client import BedrockClient
from backend.app.clients.altbedrock_client import AltBedrockClient
from backend.app.services.llm_router import LLMRouter
from backend.app.services.prompt_service import PromptService
from backend.app.schemas.prompt_schemas import PromptRequest, Provider
from backend.app.core.model_registry import ModelRegistry
from dotenv import load_dotenv

load_dotenv()


async def main():
    # Instantiate clients
    ollama_client = OllamaClient(
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    )
    bedrock_client = BedrockClient(
        base_url=os.getenv(
            "BEDROCK_BASE_URL",
            "https://xxxxxxx.execute-api.us-east-1.amazonaws.com/dev",
        )
    )
    altbedrock_client = AltBedrockClient(
        base_url=os.getenv("ALTBEDROCK_BASE_URL", "http://localhost:8001")
    )

    # Router
    router = LLMRouter(
        {
            Provider.OLLAMA: ollama_client,
            Provider.BEDROCK: bedrock_client,
            Provider.ALTBEDROCK: altbedrock_client,
        },
         model_registry=ModelRegistry(config_path="backend/app/core/models.yaml"),
    )

    # Service
    service = PromptService(router)

    # Request
    # request = PromptRequest(
    #     provider=Provider.OLLAMA, model="llava:latest", prompt="Who is Jean Luc Picard?"
    # )
    # request = PromptRequest(
    #     provider=Provider.BEDROCK, model="anthropic.claude-3-haiku", prompt="What is this image?"
    # )
    request = PromptRequest(
        provider=Provider.ALTBEDROCK, model="apac.anthropic.claude-sonnet-4-20250514-v1:0", prompt="Who is Darth Vader?"
    )

    try:
        response = await service.handle_prompt(request)
        logger.info(f"Final response: {response}")
    finally:
        await ollama_client.close()
        await bedrock_client.close()


if __name__ == "__main__":
    asyncio.run(main())
