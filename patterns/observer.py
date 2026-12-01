"""Шаблон Observer (поведінковий).

NotificationCenter (суб'єкт) після кожної операції повідомляє всіх
підписаних спостерігачів. Код операцій не знає, хто і як реагує.
NotificationCenter також є Singleton: центр сповіщень один на застосунок.
"""
import logging
from abc import ABC, abstractmethod

from database import db
from models import Notification

logger = logging.getLogger("warehouse")


class StockObserver(ABC):
    """Інтерфейс спостерігача за залишками."""

    @abstractmethod
    def update(self, product):
        """Викликається, коли змінився залишок товару."""


class NotificationCenter:
    """Суб'єкт (Subject) + Singleton."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._observers = []
        return cls._instance

    @classmethod
    def get_instance(cls):
        return cls()

    def subscribe(self, observer):
        # не підписуємо двічі спостерігача того самого класу
        if not any(type(o) is type(observer) for o in self._observers):
            self._observers.append(observer)

    def unsubscribe(self, observer):
        self._observers = [o for o in self._observers if o is not observer]

    def notify(self, product):
        for observer in self._observers:
            observer.update(product)


class LowStockObserver(StockObserver):
    """Створює сповіщення для менеджера, коли товару залишилось мало."""

    def update(self, product):
        if not product.is_low_stock():
            return
        already = Notification.query.filter_by(product_id=product.id, is_read=False).first()
        if already:
            return
        if product.quantity == 0:
            message = f"Товар «{product.name}» ({product.sku}) закінчився на складі"
        else:
            message = (f"Залишок товару «{product.name}» ({product.sku}): {product.quantity} шт. "
                       f"— досягнуто мінімального запасу ({product.min_quantity} шт.)")
        db.session.add(Notification(product=product, message=message))


class LogObserver(StockObserver):
    """Записує кожну зміну залишку в журнал (лог) застосунку."""

    def update(self, product):
        logger.info("Залишок %s (%s): %s шт.", product.name, product.sku, product.quantity)


def setup_observers():
    """Підписує спостерігачів на центр сповіщень (викликається під час запуску)."""
    center = NotificationCenter.get_instance()
    center.subscribe(LowStockObserver())
    center.subscribe(LogObserver())
    return center