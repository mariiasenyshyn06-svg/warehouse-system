"""Шаблон Builder (породжувальний).

DocumentBuilder покроково складає складний об'єкт — документ
(накладну чи акт): тип → контрагент/постачальник → позиції → build().
Роль «директора», що керує кроками, виконує WarehouseService.
"""
from datetime import datetime

from models import Counterparty, Document, DocumentItem, Supplier
from services.errors import ValidationError


class DocumentBuilder:
    PREFIX = {"incoming": "ПН", "outgoing": "ВН", "write_off": "АС"}

    def __init__(self):
        self.reset()

    def reset(self):
        self._type = None
        self._supplier = None
        self._counterparty = None
        self._user = None
        self._date = None
        self._items = []

    def set_type(self, doc_type):
        if doc_type not in Document.TYPES:
            raise ValidationError(f"Невідомий тип документа: {doc_type}")
        self._type = doc_type
        return self

    def set_partner(self, partner):
        if isinstance(partner, Supplier):
            self._supplier = partner
        elif isinstance(partner, Counterparty):
            self._counterparty = partner
        return self

    def set_user(self, user):
        self._user = user
        return self

    def set_date(self, date):
        self._date = date
        return self

    def add_item(self, product, quantity, price):
        self._items.append(DocumentItem(product=product, quantity=quantity, price=price))
        return self

    def build(self):
        """Перевіряє повноту документа, рахує суму і повертає готовий Document."""
        if self._type is None:
            raise ValidationError("Не вказано тип документа")
        if self._user is None:
            raise ValidationError("Не вказано, хто оформлює документ")
        if not self._items:
            raise ValidationError("Документ не містить жодного товару")
        if self._type == "incoming" and self._supplier is None:
            raise ValidationError("Для прибуткової накладної потрібен постачальник")
        if self._type == "outgoing" and self._counterparty is None:
            raise ValidationError("Для видаткової накладної потрібен контрагент")

        date = self._date or datetime.now()
        document = Document(
            number=self._next_number(date),
            type=self._type,
            date=date,
            supplier=self._supplier,
            counterparty=self._counterparty,
            user=self._user,
        )
        document.items = self._items
        document.total = round(sum(item.amount() for item in self._items), 2)
        self.reset()
        return document

    def _next_number(self, date):
        """Номер виду ВН-2026-0007: префікс типу, рік, порядковий номер."""
        prefix = f"{self.PREFIX[self._type]}-{date.year}-"
        count = Document.query.filter(Document.number.like(prefix + "%")).count()
        return f"{prefix}{count + 1:04d}"