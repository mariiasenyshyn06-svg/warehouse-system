"""Веб-інтерфейс: сторінки, які бачить користувач у браузері.

Сторінки лише показують «каркас», а всі дані вони отримують
з REST API через JavaScript (static/js/app.js).
"""
from functools import wraps

from flask import Blueprint, abort, g, redirect, render_template, session, url_for

from models import Document
from repositories.catalog import UserRepository

web_bp = Blueprint("web", __name__)

ADMIN_ENTITIES = {
    "products": "Товари",
    "suppliers": "Постачальники",
    "counterparties": "Контрагенти",
    "users": "Користувачі",
}


def page(*roles):
    """Сторінка доступна лише після входу; якщо вказано ролі — лише їм (адміністратору — завжди)."""

    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user_id = session.get("user_id")
            g.user = UserRepository().get(user_id) if user_id else None
            if g.user is None:
                return redirect(url_for("web.login"))
            if roles and g.user.role != "admin" and g.user.role not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapper

    return decorator


@web_bp.get("/login")
def login():
    return render_template("login.html")


@web_bp.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("web.login"))


@web_bp.get("/")
@page()
def dashboard():
    return render_template("dashboard.html")


@web_bp.get("/stock")
@page()
def stock():
    return render_template("stock.html")


@web_bp.get("/operations/<op_type>")
@page("keeper")
def operation(op_type):
    if op_type not in Document.TYPES:
        abort(404)
    return render_template("operation.html", op_type=op_type, op_title=Document.TYPES[op_type])


@web_bp.get("/documents")
@page()
def documents():
    return render_template("documents.html", types=Document.TYPES)


@web_bp.get("/documents/<int:doc_id>")
@page()
def document(doc_id):
    return render_template("document.html", doc_id=doc_id)


@web_bp.get("/reports")
@page("manager")
def reports():
    return render_template("reports.html")


@web_bp.get("/notifications")
@page("manager")
def notifications():
    return render_template("notifications.html")


@web_bp.get("/admin/<entity>")
@page("admin")
def admin(entity):
    if entity not in ADMIN_ENTITIES:
        abort(404)
    return render_template("admin.html", entity=entity, entity_title=ADMIN_ENTITIES[entity])
