


class NetwatchError(Exception):
    pass


class InsufficientCreditsError(NetwatchError):


    def __init__(self, needed: int, available: int):
        super().__init__(f"Credits kurang: butuh {needed}, tersedia {available}")
        self.needed = needed
        self.available = available


class InvalidActionError(NetwatchError):
    pass


class MaxLevelError(InvalidActionError):
    pass


class ContentError(NetwatchError):
    pass


class SaveFileError(NetwatchError):
    pass


class AuthError(NetwatchError):
    pass


class InvalidInputError(AuthError):
    pass


class UsernameTakenError(AuthError):
    pass


class InvalidCredentialsError(AuthError):
    pass
