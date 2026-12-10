"""Custom application exceptions."""


class DataSourceError(Exception):
    """Raised when the underlying job data source cannot be read or parsed."""


class InvalidFilterError(ValueError):
    """Raised when a client supplies an invalid filter parameter."""
