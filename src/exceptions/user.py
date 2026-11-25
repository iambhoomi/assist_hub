
class UserError(Exception):
    """Base exception for user-related errors."""


class InvalidUser(UserError):
    pass


class UserAlreadyExists(UserError):
    pass


class UserNotFound(UserError):
    pass
