from sqlalchemy import or_

from models import Counterparty, Document, Product, StockMovement, Supplier, User
from repositories.base import BaseRepository


class SupplierRepository(BaseRepository):
    model = Supplier


class CounterpartyRepository(BaseRepository):
    model = Counterparty

    def has_documents(self, counterparty):
        return Document.query.filter_by(counterparty_id=counterparty.id).first() is not None


class ProductRepository(BaseRepository):
    model = Product

    def get_by_sku(self, sku):
        return Product.query.filter_by(sku=sku).first()

    def search(self, text=None, supplier_id=None):
        query = Product.query
        if text:
            pattern = f"%{text}%"
            query = query.filter(or_(Product.name.ilike(pattern), Product.sku.ilike(pattern)))
        if supplier_id:
            query = query.filter_by(supplier_id=supplier_id)
        return query.order_by(Product.name).all()

    def has_movements(self, product):
        return StockMovement.query.filter_by(product_id=product.id).first() is not None


class UserRepository(BaseRepository):
    model = User

    def get_by_username(self, username):
        return User.query.filter_by(username=username).first()