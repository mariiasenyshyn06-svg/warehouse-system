"""REST API: контролери, що обробляють HTTP-запити."""

from api.auth import auth_bp
from api.crud import crud_blueprint
from api.errors import register_error_handlers
from api.operations import operations_bp
from services.catalog_service import CounterpartyService, ProductService, SupplierService


def register_api(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(crud_blueprint("products", "/api/products", ProductService()))
    app.register_blueprint(crud_blueprint("suppliers", "/api/suppliers", SupplierService()))
    app.register_blueprint(crud_blueprint("counterparties", "/api/counterparties",
                                          CounterpartyService()))
    app.register_blueprint(operations_bp)
    register_error_handlers(app)