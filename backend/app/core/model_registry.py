import yaml
from pathlib import Path
from typing import Dict, List

from backend.app.schemas.prompt_schemas import Provider
from backend.app.core.exceptions import ModelNotSupportedError


class ModelRegistry:
    def __init__(self, config_path: str):
        self.config_path = Path(config_path)
        self._models: Dict[Provider, List[str]] = {}

        self._load()

    def _load(self):
        with open(self.config_path, "r") as f:
            data = yaml.safe_load(f)

        providers = data.get("providers", {})

        for provider_name, config in providers.items():
            try:
                provider = Provider(provider_name)
            except ValueError:
                continue  # ignore unknown providers

            self._models[provider] = config.get("models", [])

    def validate(self, provider: Provider, model: str):
        if provider not in self._models:
            raise ModelNotSupportedError(
                f"No models configured for provider '{provider}'"
            )

        if model not in self._models[provider]:
            raise ModelNotSupportedError(
                f"Model '{model}' not supported for provider '{provider}'"
            )

    def get_models(self, provider: Provider) -> List[str]:
        return self._models.get(provider, [])
