from datetime import datetime

from flask import Blueprint, g, jsonify, request

from api.decorators import login_required, role_required
from repositories.operations import DocumentRepository, MovementRepository, NotificationRepository
from services.errors import NotFoundError, ValidationError
from services.warehouse_service import WarehouseService

operations_bp = Blueprint("operations", __name__, url_prefix="/api")


@operations_bp.post("/movements")
@role_required("keeper")
def create_movement():
    """Оформити надходження, відвантаження або списання.

    Тіло запиту: {"type": "outgoing", "partner_id": 1,
                  "items": [{"product_id": 3, "quantity": 5}]}
    """
    data = request.get_json(silent=True) or {}
    document = WarehouseService().process_operation(
        data.get("type"), data.get("items") or [], g.user, data.get("partner_id"))
    return jsonify(document.to_dict()), 201


@operations_bp.get("/movements")
@login_required
def list_movements():
    args = request.args
    movements = MovementRepository().search(
        product_id=args.get("product_id", type=int),
        move_type=args.get("type"),
        date_from=_parse_date(args.get("from")),
        date_to=_parse_date(args.get("to"), end_of_day=True),
    )
    return jsonify([m.to_dict() for m in movements])


@operations_bp.get("/documents")
@login_required
def list_documents():
    documents = DocumentRepository().search(request.args.get("type"))
    return jsonify([d.to_dict() for d in documents])


@operations_bp.get("/documents/<int:doc_id>")
@login_required
def get_document(doc_id):
    document = DocumentRepository().get(doc_id)
    if document is None:
        raise NotFoundError("Документ не знайдено")
    return jsonify(document.to_dict())


@operations_bp.get("/notifications")
@role_required("manager")
def list_notifications():
    only_unread = request.args.get("unread") in ("1", "true")
    return jsonify([n.to_dict() for n in NotificationRepository().search(only_unread)])


@operations_bp.post("/notifications/<int:notification_id>/read")
@role_required("manager")
def mark_read(notification_id):
    repo = NotificationRepository()
    notification = repo.get(notification_id)
    if notification is None:
        raise NotFoundError("Сповіщення не знайдено")
    repo.update(notification, {"is_read": True})
    return jsonify(notification.to_dict())


def _parse_date(value, end_of_day=False):
    """'2026-12-01' → datetime; для кінця періоду — до 23:59:59."""
    if not value:
        return None
    try:
        date = datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        raise ValidationError("Дата має бути у форматі РРРР-ММ-ДД")
    return date.replace(hour=23, minute=59, second=59) if end_of_day else date