class AccountException(Exception):
    default_code = "user_creation_error"

    def __init__(self, message, code=None):
        self.message = message
        self.code = code or self.default_code
        super().__init__(self.message)


class EmailAlreadyExistsError(AccountException):
    def __init__(self, email):
        message = f"A user with email '{email}' already exists."
        super().__init__(message, code="email_already_exists")


class ProfileCreationError(AccountException):
    def __init__(self):
        message = "Failed to create user profile."
        super().__init__(message, code="profile_creation_failed")