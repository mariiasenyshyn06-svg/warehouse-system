class AppError(Exception):
    """Базова помилка застосунку: має текст для користувача і HTTP-код."""

    status = 400

    def __init__(self, message):
        super().__init__(message)
        self.message = message


class ValidationError(AppError):
    status = 400   # некоректні дані


class AuthError(AppError):
    status = 401   # потрібно увійти в систему


class ForbiddenError(AppError):
    status = 403   # недостатньо прав


class NotFoundError(AppError):
    status = 404   # запис не знайдено