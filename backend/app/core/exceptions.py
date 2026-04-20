class LLMError(Exception):
    """
    Base class for all LLM-related errors.
    """

    pass


class LLMConnectionError(LLMError):
    """
    Raised when there is a network or connectivity issue
    with the LLM provider (e.g., Ollama, Bedrock).
    """

    pass


class LLMResponseError(LLMError):
    """
    Raised when the LLM provider returns an invalid
    or unexpected response.
    """

    pass


class ProviderNotSupportedError(LLMError):
    """
    Raised when a requested provider is not configured
    or not supported by the system.
    """

    pass


class ModelNotSupportedError(LLMError):
    """
    Raised when a model is not available for a given provider.
    (Will be useful once you add a model registry)
    """

    pass
