"""Шаблон Factory Method (породжувальний).

Творці (OperationCreator і нащадки) створюють продукти — операції руху
товарів (StockOperation і нащадки). Код, що проводить операцію, працює
лише з абстракціями і не залежить від конкретних класів.
"""
from abc import ABC, abstractmethod

from models import StockMovement
from services.errors import ValidationError


# ------------------------------------------------------------- продукти
class StockOperation(ABC):
    """Абстрактний продукт: одна операція з одним товаром."""

    type = None

    def __init__(self, product, quantity):
        self.product = product
        self.quantity = quantity

    @abstractmethod
    def apply(self):
        """Змінює залишок товару на складі."""

    def validate(self):
        if self.quantity <= 0:
            raise ValidationError("Кількість має бути більшою за 0")

    def to_movement(self, document):
        """Створює запис для журналу руху товарів."""
        return StockMovement(product=self.product, document=document, type=self.type,
                             quantity=self.quantity, date=document.date)


class Incoming(StockOperation):
    """Надходження: товар приходить на склад."""

    type = "incoming"

    def apply(self):
        self.validate()
        self.product.quantity += self.quantity


class Outgoing(StockOperation):
    """Відвантаження: товар іде клієнту. Не можна відвантажити більше, ніж є."""

    type = "outgoing"

    def validate(self):
        super().validate()
        if self.quantity > self.product.quantity:
            raise ValidationError(
                f"Недостатньо товару «{self.product.name}»: на складі "
                f"{self.product.quantity} шт., потрібно {self.quantity} шт.")

    def apply(self):
        self.validate()
        self.product.quantity -= self.quantity


class WriteOff(StockOperation):
    """Списання: зіпсований або втрачений товар. Не можна списати більше, ніж є."""

    type = "write_off"

    def validate(self):
        super().validate()
        if self.quantity > self.product.quantity:
            raise ValidationError(
                f"Не можна списати {self.quantity} шт. товару «{self.product.name}»: "
                f"на складі лише {self.product.quantity} шт.")

    def apply(self):
        self.validate()
        self.product.quantity -= self.quantity


# --------------------------------------------------------------- творці
class OperationCreator(ABC):
    """Абстрактний творець з фабричним методом create_operation()."""

    @abstractmethod
    def create_operation(self, product, quantity):
        """Фабричний метод: нащадок вирішує, яку саме операцію створити."""

    def process(self, product, quantity):
        """Загальна логіка для всіх операцій: створити і застосувати."""
        operation = self.create_operation(product, quantity)
        operation.apply()
        return operation


class IncomingCreator(OperationCreator):
    def create_operation(self, product, quantity):
        return Incoming(product, quantity)


class OutgoingCreator(OperationCreator):
    def create_operation(self, product, quantity):
        return Outgoing(product, quantity)


class WriteOffCreator(OperationCreator):
    def create_operation(self, product, quantity):
        return WriteOff(product, quantity)