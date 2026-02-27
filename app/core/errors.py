class DomainError(Exception):
    """Base class for domain-level errors"""
    pass

class NotFoundError(DomainError):
    pass

class ConflictError(DomainError):
    pass

class PermissionDeniedError(DomainError):
    pass