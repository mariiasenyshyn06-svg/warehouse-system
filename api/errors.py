from flask import jsonify

from services.errors import AppError


def register_error_handlers(app):
    """Усі помилки API повертаються в одному форматі: {"error": "текст"}."""

    @app.errorhandler(AppError)
    def handle_app_error(error):
        return jsonify({"error": error.message}), error.status

    @app.errorhandler(403)
    def handle_forbidden(error):
        return jsonify({"error": "Недостатньо прав для цієї сторінки"}), 403

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({"error": "Ресурс не знайдено"}), 404

    @app.errorhandler(405)
    def handle_not_allowed(error):
        return jsonify({"error": "Метод не дозволено"}), 405
