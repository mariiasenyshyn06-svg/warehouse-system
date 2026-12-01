from functools import wraps

from flask import g, session

from repositories.catalog import UserRepository
from services.errors import AuthError, ForbiddenError


def login_required(view):
    """Пускає далі лише користувача, який увійшов у систему."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        user_id = session.get("user_id")
        user = UserRepository().get(user_id) if user_id else None
        if user is None:
            raise AuthError("Потрібно увійти в систему")
        g.user = user
        return view(*args, **kwargs)

    return wrapper


def role_required(*roles):
    """Пускає далі лише вказані ролі. Адміністратор має всі права
    (на Use Case діаграмі Адміністратор успадковує Менеджера)."""

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(*args, **kwargs):
            if g.user.role != "admin" and g.user.role not in roles:
                raise ForbiddenError("Недостатньо прав для цієї дії")
            return view(*args, **kwargs)

        return wrapper

    return decorator