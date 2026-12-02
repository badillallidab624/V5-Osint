"""Provider-layer errors."""

from ..exceptions import InvalidSearchResultError, ProviderNotFoundError


class ProviderError(RuntimeError):
    """Base error for provider execution failures."""


class ProviderConfigurationError(ProviderError):
    """A provider is missing required configuration."""


class ProviderAuthenticationError(ProviderError):
    """The provider transport rejected its configured authentication."""


class ProviderConnectionError(ProviderError):
    """The provider transport could not complete its request."""


class ProviderNotImplementedError(NotImplementedError):
    """A provider placeholder has no live search implementation."""


class ProviderRateLimitError(ProviderError):
    """The provider transport reported a rate limit."""


class ProviderResponseError(ProviderError):
    """A provider response could not be normalized."""


class ProviderTimeoutError(ProviderError):
    """The provider transport timed out."""


__all__ = [
    "InvalidSearchResultError",
    "ProviderAuthenticationError",
    "ProviderConfigurationError",
    "ProviderConnectionError",
    "ProviderError",
    "ProviderNotFoundError",
    "ProviderNotImplementedError",
    "ProviderRateLimitError",
    "ProviderResponseError",
    "ProviderTimeoutError",
]
