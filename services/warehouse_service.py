from database import db
from patterns.builder import DocumentBuilder
from patterns.factory import IncomingCreator, OutgoingCreator, WriteOffCreator
from patterns.observer import NotificationCenter
from repositories.catalog import CounterpartyRepository, ProductRepository, SupplierRepository
from services.base_service import to_number
from services.errors import NotFoundError, ValidationError


class WarehouseService:
    """GRASP Controller: проводить складську операцію від початку до кінця.

    Поєднує шаблони: Factory Method (операція) → Builder (документ)
    → Observer (сповіщення) → Singleton (одне підключення до БД).
    """

    def __init__(self):
        self.creators = {
            "incoming": IncomingCreator(),
            "outgoing": OutgoingCreator(),
            "write_off": WriteOffCreator(),
        }
        self.notifier = NotificationCenter.get_instance()
        self.products = ProductRepository()

    def process_operation(self, op_type, items, user, partner_id=None, date=None):
        creator = self.creators.get(op_type)
        if creator is None:
            raise ValidationError("Тип операції має бути: incoming, outgoing або write_off")
        if not items:
            raise ValidationError("Додайте хоча б один товар")

        builder = DocumentBuilder().set_type(op_type).set_user(user).set_date(date)
        partner = self._get_partner(op_type, partner_id)
        if partner is not None:
            builder.set_partner(partner)

        try:
            done = []
            for row in items:
                product_id = to_number(row.get("product_id"), "Товар", int, 1)
                product = self.products.get(product_id)
                if product is None:
                    raise NotFoundError(f"Товар з id={product_id} не знайдено")
                quantity = to_number(row.get("quantity"), "Кількість", int, 1)
                price = to_number(row.get("price", product.price), "Ціна", float)

                operation = creator.process(product, quantity)      # Factory Method
                builder.add_item(product, quantity, price)           # Builder
                done.append(operation)

            document = builder.build()                               # Builder
            db.session.add(document)
            for operation in done:
                db.session.add(operation.to_movement(document))
                self.notifier.notify(operation.product)              # Observer
            db.session.commit()
            return document
        except Exception:
            db.session.rollback()   # якщо помилка — жодних часткових змін
            raise

    @staticmethod
    def _get_partner(op_type, partner_id):
        if op_type == "write_off":
            return None
        if not partner_id:
            label = "постачальника" if op_type == "incoming" else "контрагента"
            raise ValidationError(f"Оберіть {label}")
        partner_id = to_number(partner_id, "Партнер", int, 1)
        repo = SupplierRepository() if op_type == "incoming" else CounterpartyRepository()
        partner = repo.get(partner_id)
        if partner is None:
            raise NotFoundError("Постачальника чи контрагента не знайдено")
        return partner