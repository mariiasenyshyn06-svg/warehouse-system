from flask import Blueprint, jsonify, request

from api.decorators import login_required, role_required


def crud_blueprint(name, url_prefix, service, read_role=None):
    """Створює стандартний набір REST-ендпоінтів для довідника.

    GET    /api/<ресурс>        — список (будь-який користувач)
    GET    /api/<ресурс>/<id>   — один запис (будь-який користувач)
    POST   /api/<ресурс>        — створити (лише адміністратор)
    PUT    /api/<ресурс>/<id>   — змінити (лише адміністратор)
    DELETE /api/<ресурс>/<id>   — видалити (лише адміністратор)
    """
    bp = Blueprint(name, __name__, url_prefix=url_prefix)
    # хто може переглядати: будь-хто після входу або лише вказана роль
    can_read = role_required(read_role) if read_role else login_required

    @bp.get("")
    @can_read
    def list_items():
        return jsonify([item.to_dict() for item in service.get_all(request.args)])

    @bp.get("/<int:item_id>")
    @can_read
    def get_item(item_id):
        return jsonify(service.get(item_id).to_dict())

    @bp.post("")
    @role_required("admin")
    def create_item():
        item = service.create(request.get_json(silent=True) or {})
        return jsonify(item.to_dict()), 201

    @bp.put("/<int:item_id>")
    @role_required("admin")
    def update_item(item_id):
        item = service.update(item_id, request.get_json(silent=True) or {})
        return jsonify(item.to_dict())

    @bp.delete("/<int:item_id>")
    @role_required("admin")
    def delete_item(item_id):
        service.delete(item_id)
        return "", 204

    return bp
