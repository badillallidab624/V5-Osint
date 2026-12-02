"""Errors raised by the collection orchestration layer."""


class CollectionOrchestrationError(RuntimeError):
    """The investigation could not complete because an orchestration step failed."""


class InvalidSearchResultError(ValueError):
    """A search provider returned a result that cannot be normalized."""


class InvalidStatusTransitionError(ValueError):
    """A collection job was asked to move to an invalid lifecycle state."""


class ProviderNotFoundError(LookupError):
    """No provider is registered under the requested name."""
