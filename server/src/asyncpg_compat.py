"""Compatibility shim — provides asyncpg exception classes as stubs."""

class UniqueViolationError(Exception):
    """Raised when a UNIQUE constraint is violated."""
    pass


class ForeignKeyViolationError(Exception):
    """Raised when a FOREIGN KEY constraint is violated."""
    pass
