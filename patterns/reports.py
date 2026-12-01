"""Шаблон Template Method (поведінковий).

BaseReport.generate() — шаблонний метод: однаковий алгоритм для всіх звітів
(зібрати дані → обробити → підсумувати). Нащадки перевизначають лише кроки.
"""
from abc import ABC, abstractmethod
from collections import defaultdict
from datetime import datetime, timedelta

from models import Document, DocumentItem, Product, StockMovement

SIGN = {"incoming": 1, "outgoing": -1, "write_off": -1}


class BaseReport(ABC):
    title = "Звіт"

    def __init__(self, **params):
        self.params = params

    def generate(self):
        """Шаблонний метод: порядок кроків однаковий для всіх звітів."""
        data = self.collect_data()
        rows = self.process(data)
        return {
            "title": self.title,
            "generated_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "params": {k: str(v) for k, v in self.params.items()},
            "rows": rows,
            "summary": self.summary(rows),
        }

    @abstractmethod
    def collect_data(self):
        """Крок 1: отримати потрібні дані з БД."""

    @abstractmethod
    def process(self, data):
        """Крок 2: перетворити дані на рядки звіту."""

    def summary(self, rows):
        """Крок 3 (необов'язковий): підсумки. За замовчуванням — кількість рядків."""
        return {"rows": len(rows)}


class StockOnDateReport(BaseReport):
    """Стан складу на певну дату: залишок кожного товару, обчислений з журналу руху."""

    title = "Стан складу на дату"

    def collect_data(self):
        end = datetime.combine(self.params["date"], datetime.max.time())
        products = Product.query.order_by(Product.name).all()
        movements = StockMovement.query.filter(StockMovement.date <= end).all()
        return products, movements

    def process(self, data):
        products, movements = data
        balance = defaultdict(int)
        for m in movements:
            balance[m.product_id] += SIGN[m.type] * m.quantity
        rows = []
        for p in products:
            quantity = balance[p.id]
            rows.append({
                "sku": p.sku, "name": p.name,
                "supplier": p.supplier.name if p.supplier else "",
                "quantity": quantity, "price": p.price,
                "value": round(quantity * p.price, 2),
                "low_stock": quantity <= p.min_quantity,
            })
        return rows

    def summary(self, rows):
        return {
            "positions": len(rows),
            "total_quantity": sum(r["quantity"] for r in rows),
            "total_value": round(sum(r["value"] for r in rows), 2),
            "low_stock": sum(1 for r in rows if r["low_stock"]),
        }


class MovementDynamicsReport(BaseReport):
    """Динаміка руху товарів: скільки надійшло, відвантажено і списано по днях."""

    title = "Динаміка руху товарів"

    def collect_data(self):
        start = datetime.combine(self.params["date_from"], datetime.min.time())
        end = datetime.combine(self.params["date_to"], datetime.max.time())
        return StockMovement.query.filter(StockMovement.date.between(start, end)).all()

    def process(self, movements):
        by_day = defaultdict(lambda: {"incoming": 0, "outgoing": 0, "write_off": 0})
        for m in movements:
            by_day[m.date.date()][m.type] += m.quantity
        rows = []
        day = self.params["date_from"]
        while day <= self.params["date_to"]:
            values = by_day[day]
            rows.append({"date": day.strftime("%d.%m.%Y"), **values})
            day += timedelta(days=1)
        return rows

    def summary(self, rows):
        return {key: sum(r[key] for r in rows) for key in ("incoming", "outgoing", "write_off")}


class ValuationReport(BaseReport):
    """Фінансова оцінка товарних залишків: за закупівельною і за продажною ціною."""

    title = "Фінансова оцінка товарних залишків"

    def collect_data(self):
        products = Product.query.order_by(Product.name).all()
        purchases = (DocumentItem.query.join(Document)
                     .filter(Document.type == "incoming").all())
        return products, purchases

    def process(self, data):
        products, purchases = data
        bought_qty = defaultdict(int)
        bought_sum = defaultdict(float)
        for item in purchases:
            bought_qty[item.product_id] += item.quantity
            bought_sum[item.product_id] += item.amount()
        rows = []
        for p in products:
            # середньозважена закупівельна ціна; якщо закупівель не було — продажна ціна
            cost = bought_sum[p.id] / bought_qty[p.id] if bought_qty[p.id] else p.price
            rows.append({
                "sku": p.sku, "name": p.name,
                "supplier": p.supplier.name if p.supplier else "",
                "quantity": p.quantity,
                "cost_price": round(cost, 2), "sale_price": p.price,
                "cost_value": round(p.quantity * cost, 2),
                "sale_value": round(p.quantity * p.price, 2),
            })
        return rows

    def summary(self, rows):
        cost = round(sum(r["cost_value"] for r in rows), 2)
        sale = round(sum(r["sale_value"] for r in rows), 2)
        by_supplier = defaultdict(float)
        for r in rows:
            by_supplier[r["supplier"]] += r["cost_value"]
        return {
            "cost_value": cost,
            "sale_value": sale,
            "margin": round(sale - cost, 2),
            "by_supplier": [{"supplier": k, "cost_value": round(v, 2)}
                            for k, v in sorted(by_supplier.items(), key=lambda x: -x[1])],
        }
