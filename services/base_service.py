from services.errors import NotFoundError, ValidationError


class BaseService:
    """Бізнес-логіка для однієї сутності: перевірка даних перед збереженням."""

    repository = None
    fields = ()          # поля, які дозволено змінювати через API
    required = ()        # обов'язкові поля під час створення
    title = "Запис"

    def get_all(self, params=None):
        return self.repository.get_all()

    def get(self, item_id):
        obj = self.repository.get(item_id)
        if obj is None:
            raise NotFoundError(f"{self.title} з id={item_id} не знайдено")
        return obj

    def create(self, data):
        clean = self._clean(data)
        missing = [f for f in self.required if clean.get(f) in (None, "")]
        if missing:
            raise ValidationError("Не заповнені обов'язкові поля: " + ", ".join(missing))
        self.validate(clean, None)
        return self.repository.add(self.repository.model(**clean))

    def update(self, item_id, data):
        obj = self.get(item_id)
        clean = self._clean(data)
        self.validate(clean, obj)
        return self.repository.update(obj, clean)

    def delete(self, item_id):
        obj = self.get(item_id)
        self.check_delete(obj)
        self.repository.delete(obj)

    # --- кроки, які нащадки перевизначають за потреби
    def validate(self, data, obj):
        if "name" in data and not str(data["name"]).strip():
            raise ValidationError("Назва не може бути порожньою")

    def check_delete(self, obj):
        pass

    def _clean(self, data):
        return {key: data[key] for key in self.fields if key in data}


def to_number(value, label, kind=float, minimum=0):
    """Перетворює значення на число й перевіряє, що воно не менше за minimum."""
    try:
        number = kind(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label}: має бути числом")
    if number < minimum:
        raise ValidationError(f"{label}: не може бути меншим за {minimum}")
    return number