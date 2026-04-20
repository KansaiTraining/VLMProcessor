from typing import Dict
from backend.app.clients import bedrock_client
from backend.app.clients.base import LLMClient
from backend.app.schemas.prompt_schemas import Provider

from backend.app.core.exceptions import ProviderNotSupportedError


class LLMRouter:
    def __init__(self, clients: Dict[Provider, LLMClient]):
        self.clients = clients

    def get_client(self, provider: Provider) -> LLMClient:
        if provider not in self.clients:
            raise ProviderNotSupportedError(f"Provider '{provider}' is not configured")

        return self.clients[provider]


# Example usage:
# from backend.app.clients.ollama_client import OllamaClient
# from backend.app.clients.bedrock_client import BedrockClient
# from backend.app.schemas.prompt_schemas import Provider, PromptRequest

# request = PromptRequest(
#     provider=Provider.OLLAMA,
#     model="llava",
#     prompt="Who is Jean Luc Picard?"
# )

# ollama_client = OllamaClient(base_url="http://localhost:11434")
# bedrock_client = BedrockClient(base_url="https://eXXXXXg.execute-api.us-east-1.amazonaws.com")

# router = LLMRouter({
#     Provider.OLLAMA: ollama_client,
#     Provider.BEDROCK: bedrock_client,
# })

# client = router.get_client(request.provider)

# result = await client.send_prompt(
#     model=request.model,
#     prompt=request.prompt,
#     images=request.images,
#     system=request.system,
#     temperature=request.temperature,
#     max_new_tokens=request.max_new_tokens,
# )
