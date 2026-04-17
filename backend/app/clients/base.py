from typing import Protocol, Optional, List, Dict, Any


class LLMClient(Protocol):
    async def send_prompt(
        self,
        model: str,
        prompt: str,
        images: Optional[List[str]] = None,
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_new_tokens: int = 2048,
    ) -> Dict[str, Any]: ...
