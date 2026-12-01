import re

from models import Counterparty
from repositories.catalog import CounterpartyRepository, ProductRepository, SupplierRepository
from services.base_service import BaseService, to_number
from services.errors import ValidationError

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def check_email(data):
    email = data.get("email")
    if email and not EMAIL_RE.match(email):
        raise ValidationError("Некоректний email")


class SupplierService(BaseService):
    repository = SupplierRepository()
    fields = ("name", "phone", "email", "address")
    required = ("name",)
    title = "Постачальника"

    def validate(self, data, obj):
        super().validate(data, obj)
        check_email(data)

    def check_delete(self, supplier):
        if supplier.products:
            raise ValidationError("Не можна видалити постачальника, у якого є товари")


class CounterpartyService(BaseService):
    repository = CounterpartyRepository()
    fields = ("name", "kind", "phone", "email")
    required = ("name",)
    title = "Контрагента"

    def validate(self, data, obj):
        super().validate(data, obj)
        check_email(data)
        if "kind" in data and data["kind"] not in Counterparty.KINDS:
            raise ValidationError("Тип контрагента має бути: " + ", ".join(Counterparty.KINDS))

    def check_delete(self, counterparty):
        if self.repository.has_documents(counterparty):
            raise ValidationError("Не можна видалити контрагента, на якого оформлено документи")


class ProductService(BaseService):
    repository = ProductRepository()
    # quantity навмисно відсутня: залишок змінюється ЛИШЕ через документи
    fields = ("name", "sku", "price", "min_quantity", "supplier_id")
    required = ("name", "sku", "price", "supplier_id")
    title = "Товар"

    def get_all(self, params=None):
        params = params or {}
        supplier_id = str(params.get("supplier_id") or "")
        products = self.repository.search(params.get("q"),
                                          int(supplier_id) if supplier_id.isdigit() else None)
        if params.get("low_stock") in ("1", "true"):
            products = [p for p in products if p.is_low_stock()]
        return products

    def validate(self, data, obj):
        super().validate(data, obj)
        if "price" in data:
            data["price"] = to_number(data["price"], "Ціна", float)
        if "min_quantity" in data:
            data["min_quantity"] = to_number(data["min_quantity"], "Мінімальний запас", int)
        if "sku" in data:
            data["sku"] = str(data["sku"]).strip().upper()
            existing = self.repository.get_by_sku(data["sku"])
            if existing is not None and existing is not obj:
                raise ValidationError(f"Товар з артикулом {data['sku']} вже існує")
        if "supplier_id" in data:
            data["supplier_id"] = to_number(data["supplier_id"], "Постачальник", int, 1)
            if SupplierRepository().get(data["supplier_id"]) is None:
                raise ValidationError("Такого постачальника не існує")

    def check_delete(self, product):
        if self.repository.has_movements(product):
            raise ValidationError("Не можна видалити товар, з яким уже були операції")