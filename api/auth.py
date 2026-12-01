from flask import Blueprint, g, jsonify, request, session

from api.decorators import login_required
from repositories.catalog import UserRepository
from services.errors import AuthError

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    user = UserRepository().get_by_username(data.get("username", ""))
    if user is None or not user.check_password(data.get("password", "")):
        raise AuthError("Невірний логін або пароль")
    session.clear()
    session["user_id"] = user.id
    return jsonify(user.to_dict())


@auth_bp.post("/logout")
def logout():
    session.clear()
    return jsonify({"message": "Ви вийшли з системи"})


@auth_bp.get("/me")
@login_required
def me():
    return jsonify(g.user.to_dict())