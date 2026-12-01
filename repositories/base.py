from database import db


class BaseRepository:
    """Шар доступу до даних (Repository): усі звернення до БД для однієї моделі.

    Сервіси не працюють з базою напряму, а лише через репозиторії
    (GRASP Low Coupling, SOLID SRP).
    """

    model = None

    def get(self, item_id):
        return db.session.get(self.model, item_id)

    def get_all(self):
        return self.model.query.order_by(self.model.id).all()

    def add(self, obj):
        db.session.add(obj)
        db.session.commit()
        return obj

    def update(self, obj, data):
        for key, value in data.items():
            setattr(obj, key, value)
        db.session.commit()
        return obj

    def delete(self, obj):
        db.session.delete(obj)
        db.session.commit()