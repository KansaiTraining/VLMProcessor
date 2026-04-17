import asyncio
from loguru import logger
import os

from backend.app.clients.ollama_client import OllamaClient
from backend.app.clients.bedrock_client import BedrockClient
from backend.app.services.llm_router import LLMRouter
from backend.app.services.prompt_service import PromptService
from backend.app.schemas.prompt_schemas import PromptRequest, Provider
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

    # Router
    router = LLMRouter(
        {
            Provider.OLLAMA: ollama_client,
            Provider.BEDROCK: bedrock_client,
        }
    )

    # Service
    service = PromptService(router)

    # Request
    request = PromptRequest(
        provider=Provider.OLLAMA, model="llava", prompt="Who is Jean Luc Picard?"
    )
    # request = PromptRequest(
    #     provider=Provider.BEDROCK, model="fake-model", prompt="What is this image?"
    # )

    try:
        response = await service.handle_prompt(request)
        logger.info(f"Final response: {response}")
    finally:
        await ollama_client.close()
        await bedrock_client.close()


if __name__ == "__main__":
    asyncio.run(main())
