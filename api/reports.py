from datetime import date, datetime, timedelta

from flask import Blueprint, jsonify, request

from api.decorators import role_required
from patterns.reports import MovementDynamicsReport, StockOnDateReport, ValuationReport
from services.errors import ValidationError

reports_bp = Blueprint("reports", __name__, url_prefix="/api/reports")


def _date(name, default):
    value = request.args.get(name)
    if not value:
        return default
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError("Дата має бути у форматі РРРР-ММ-ДД")


@reports_bp.get("/stock")
@role_required("manager")
def stock_on_date():
    return jsonify(StockOnDateReport(date=_date("date", date.today())).generate())


@reports_bp.get("/movements")
@role_required("manager")
def movement_dynamics():
    date_to = _date("to", date.today())
    date_from = _date("from", date_to - timedelta(days=29))
    if date_from > date_to:
        raise ValidationError("Початкова дата не може бути пізнішою за кінцеву")
    return jsonify(MovementDynamicsReport(date_from=date_from, date_to=date_to).generate())


@reports_bp.get("/valuation")
@role_required("manager")
def valuation():
    return jsonify(ValuationReport().generate())
