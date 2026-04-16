class DomainError(Exception):
    pass


class MovieNotFoundError(DomainError):
    pass


class MovieConflictError(DomainError):
    pass


class MovieValidationError(DomainError):
    pass


class PersistenceError(DomainError):
    pass