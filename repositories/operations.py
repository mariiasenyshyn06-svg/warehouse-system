from models import Document, Notification, StockMovement
from repositories.base import BaseRepository


class DocumentRepository(BaseRepository):
    model = Document

    def search(self, doc_type=None):
        query = Document.query
        if doc_type:
            query = query.filter_by(type=doc_type)
        return query.order_by(Document.date.desc()).all()


class MovementRepository(BaseRepository):
    model = StockMovement

    def search(self, product_id=None, move_type=None, date_from=None, date_to=None):
        query = StockMovement.query
        if product_id:
            query = query.filter_by(product_id=product_id)
        if move_type:
            query = query.filter_by(type=move_type)
        if date_from:
            query = query.filter(StockMovement.date >= date_from)
        if date_to:
            query = query.filter(StockMovement.date <= date_to)
        return query.order_by(StockMovement.date.desc()).all()


class NotificationRepository(BaseRepository):
    model = Notification

    def search(self, only_unread=False):
        query = Notification.query
        if only_unread:
            query = query.filter_by(is_read=False)
        return query.order_by(Notification.created_at.desc()).all()