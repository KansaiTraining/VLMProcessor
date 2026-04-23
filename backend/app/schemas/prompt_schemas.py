from pydantic import BaseModel, field_validator
from typing import Optional, Dict, List, Any, Union
from enum import Enum


class Provider(str, Enum):
    OLLAMA = "ollama"
    BEDROCK = "bedrock"
    ALTBEDROCK = "altbedrock"


class PromptRequest(BaseModel):
    provider: Provider
    model: str
    prompt: str
    images: Optional[List[str]] = None
    system: Optional[str] = None
    temperature: float = 0.7
    max_new_tokens: int = 2048

    # 👇 NEW
    format: Optional[Union[str, Dict[str, Any]]] = None

    @field_validator("format")
    @classmethod
    def validate_format(cls, v):
        if isinstance(v, str) and v != "json":
            raise ValueError("format string must be 'json'")
        return v

    @field_validator("system", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        if v == "":
            return None
        return v

    @field_validator("images", mode="before")
    @classmethod
    def _normalize_images(cls, v: Any) -> Optional[List[str]]:
        if v is None:
            return None

        # If single string, treat as one-image payload
        if isinstance(v, str):
            s = v.strip()
            return [s] if s else None

        # If already a list, clean items
        if isinstance(v, list):
            cleaned: List[str] = []
            for item in v:
                if not isinstance(item, str):
                    continue
                s = item.strip()
                if s:
                    cleaned.append(s)
            return cleaned if cleaned else None

        # Unrecognized type -> reject by leaving to pydantic default validation
        return v


class PromptResponse(BaseModel):
    provider: Provider
    model: str
    prompt: str
    response: str
    metadata: Optional[Dict[str, Any]] = None
