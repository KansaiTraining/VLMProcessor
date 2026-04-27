from loguru import logger

from backend.app.services.llm_router import LLMRouter
from backend.app.schemas.prompt_schemas import PromptRequest, PromptResponse


class PromptService:
    def __init__(self, router: LLMRouter):
        self.router = router

    async def handle_prompt(self, request: PromptRequest) -> PromptResponse:
        client = self.router.get_client(request.provider, request.model)

        result = await client.send_prompt(
            model=request.model,
            prompt=request.prompt,
            images=request.images,
            system=request.system,
            temperature=request.temperature,
            max_new_tokens=request.max_new_tokens,
            format=request.format,  # 👈 IMPORTANT
        )

        logger.info(f"Received result from {request.provider.value} client")
        logger.trace(f"Full response: {result}")

        # Normalize response (important!)
        response_text = result.get("response") or result.get("output") or result.get("text") or ""

        return PromptResponse(
            provider=request.provider,
            model=request.model,
            prompt=request.prompt,
            response=response_text,
            metadata=result,  # keep full raw response for debugging/evaluation
        )
