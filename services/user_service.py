from flask import g

from models import User
from repositories.catalog import UserRepository
from repositories.operations import DocumentRepository
from services.base_service import BaseService
from services.errors import ValidationError


class UserService(BaseService):
    """Керування користувачами (лише для адміністратора)."""

    repository = UserRepository()
    fields = ("username", "role", "password")
    required = ("username", "role", "password")
    title = "Користувача"

    def create(self, data):
        clean = self._clean(data)
        missing = [f for f in self.required if not clean.get(f)]
        if missing:
            raise ValidationError("Не заповнені обов'язкові поля: " + ", ".join(missing))
        self.validate(clean, None)
        password = clean.pop("password")
        user = User(**clean)
        user.set_password(password)
        return self.repository.add(user)

    def update(self, item_id, data):
        user = self.get(item_id)
        clean = self._clean(data)
        if not clean.get("password"):
            clean.pop("password", None)      # порожній пароль = не змінювати
        self.validate(clean, user)
        password = clean.pop("password", None)
        if password:
            user.set_password(password)
        return self.repository.update(user, clean)

    def validate(self, data, user):
        if "username" in data:
            data["username"] = str(data["username"]).strip()
            if not data["username"]:
                raise ValidationError("Логін не може бути порожнім")
            existing = self.repository.get_by_username(data["username"])
            if existing is not None and existing is not user:
                raise ValidationError("Такий логін уже зайнятий")
        if "role" in data and data["role"] not in User.ROLES:
            raise ValidationError("Роль має бути: " + ", ".join(User.ROLES))
        if data.get("password") and len(data["password"]) < 6:
            raise ValidationError("Пароль має містити щонайменше 6 символів")

    def check_delete(self, user):
        if user.id == g.user.id:
            raise ValidationError("Не можна видалити власний обліковий запис")
        if any(d.user_id == user.id for d in DocumentRepository().get_all()):
            raise ValidationError("Не можна видалити користувача, який оформлював документи")
