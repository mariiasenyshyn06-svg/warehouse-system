# 📦 Система складського обліку

Курсова робота з дисципліни «Документування програмного забезпечення та шаблони проєктування».
Варіант 2 — інформаційна система для обліку товарів на складі.

Веб-застосунок з REST API, клієнтською та адміністративною частинами,
побудований із застосуванням шаблонів проєктування GoF, принципів SOLID і GRASP.

---

## Можливості

- **Реєстрація товарів**: назва, артикул, кількість, ціна, постачальник, мінімальний запас.
- **Облік руху товарів**: надходження, відвантаження, списання. Один документ може містити кілька товарів.
- **Контроль залишків**: не можна відвантажити чи списати більше, ніж є на складі.
- **Автоматичне сповіщення про мінімальний запас** для менеджера.
- **Накладні та акти**: прибуткова накладна (ПН), видаткова накладна (ВН), акт списання (АС)
  з автоматичною нумерацією та друкованою формою (друк або збереження в PDF).
- **Облік постачальників і контрагентів**.
- **Звіти**:
  - стан складу на певну дату;
  - динаміка руху товарів за період (таблиця + графік);
  - фінансова оцінка товарних залишків (за закупівельною ціною та ціною продажу).
- **Ролі користувачів**: комірник, менеджер, адміністратор.
- **Адмін-частина**: керування товарами, постачальниками, контрагентами та користувачами.

## Технології

| Частина | Технології |
|---|---|
| Бекенд | Python 3, Flask, REST API (JSON) |
| База даних | SQLite, SQLAlchemy (ORM), Flask-SQLAlchemy |
| Фронтенд | HTML, Jinja2, JavaScript (fetch API), Bootstrap 5, Chart.js |
| Безпека | хешування паролів (Werkzeug), сесії Flask, перевірка ролей |
| Моделювання | UML: Use Case, діаграма класів, ER-діаграма (draw.io) |

## Шаблони проєктування

| Шаблон GoF | Група | Де застосовано |
|---|---|---|
| **Singleton** | породжувальний | `database.py` — єдине підключення до БД; `NotificationCenter` — єдиний центр сповіщень |
| **Factory Method** | породжувальний | `patterns/factory.py` — творці `IncomingCreator`, `OutgoingCreator`, `WriteOffCreator` створюють операції руху товарів |
| **Builder** | породжувальний | `patterns/builder.py` — `DocumentBuilder` покроково складає накладні та акти |
| **Observer** | поведінковий | `patterns/observer.py` — `LowStockObserver` і `LogObserver` реагують на зміну залишків |
| **Template Method** | поведінковий | `patterns/reports.py` — `BaseReport.generate()` задає алгоритм для трьох звітів |

Детальне обґрунтування — у [docs/patterns.md](docs/patterns.md).

**GRASP:** Controller (`WarehouseService`), Information Expert (`Product.is_low_stock()`),
Creator (фабрика та будівельник), Low Coupling, High Cohesion.
**SOLID:** SRP (окремі шари), OCP (нові операції та звіти — нові класи),
LSP (будь-яка операція замінює `StockOperation`), ISP (`StockObserver` з одним методом),
DIP (сервіси залежать від абстракцій).

## Архітектура

```
Браузер (HTML + JS)  →  REST API (api/)  →  Сервіси (services/)  →  Репозиторії (repositories/)  →  SQLite
                                                   ↓
                                    Шаблони GoF (patterns/)
```

## Структура проєкту

```
warehouse-system/
├── app.py              # створення та запуск застосунку
├── config.py           # налаштування
├── database.py         # Singleton: підключення до БД
├── seed.py             # тестові дані
├── models/             # сутності (таблиці БД)
├── repositories/       # доступ до даних
├── services/           # бізнес-логіка та валідація
├── patterns/           # реалізації шаблонів GoF
├── api/                # REST API
├── web/                # маршрути сторінок
├── templates/          # HTML-сторінки
├── static/             # CSS і JavaScript
└── docs/               # діаграми, опис шаблонів, скриншоти
```

## Діаграми

| Use Case | Діаграма класів | ER-діаграма |
|---|---|---|
| ![Use Case](docs/use-case.png) | ![Класи](docs/class-diagram.png) | ![ER](docs/er-diagram.png) |

---

## Встановлення та запуск

### Вимоги
- Python 3.10 або новіший
- Git

### macOS / Linux
```bash
git clone https://github.com/mariiasenyshyn06-svg/warehouse-system.git
cd warehouse-system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 seed.py          # створює базу і заповнює її тестовими даними
python3 app.py           # запускає сервер
```

### Windows
```bash
git clone https://github.com/mariiasenyshyn06-svg/warehouse-system.git
cd warehouse-system
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed.py
python app.py
```

Після запуску відкрийте у браузері: **http://127.0.0.1:5001**

### Тестові користувачі

| Логін | Пароль | Роль | Що може |
|---|---|---|---|
| `keeper` | `keeper123` | комірник | надходження, відвантаження, списання, залишки, документи |
| `manager` | `manager123` | менеджер | залишки, документи, звіти, сповіщення |
| `admin` | `admin123` | адміністратор | усе + керування довідниками та користувачами |

> `python3 seed.py` щоразу створює базу заново: видаляє всі дані та додає 5 постачальників,
> 4 контрагенти, 20 товарів, 3 користувачів та історію операцій за останні 30 днів.

---

## REST API

Усі відповіді у форматі JSON. Помилки: `{"error": "текст"}` з кодами 400 / 401 / 403 / 404.

| Метод | Адреса | Опис | Доступ |
|---|---|---|---|
| POST | `/api/auth/login` | вхід (`username`, `password`) | усі |
| POST | `/api/auth/logout` | вихід | усі |
| GET | `/api/auth/me` | поточний користувач | після входу |
| GET | `/api/products` | список товарів (`?q=`, `?supplier_id=`, `?low_stock=1`) | після входу |
| GET / POST / PUT / DELETE | `/api/products[/<id>]` | товари | зміни — адміністратор |
| GET / POST / PUT / DELETE | `/api/suppliers[/<id>]` | постачальники | зміни — адміністратор |
| GET / POST / PUT / DELETE | `/api/counterparties[/<id>]` | контрагенти | зміни — адміністратор |
| GET / POST / PUT / DELETE | `/api/users[/<id>]` | користувачі | адміністратор |
| POST | `/api/movements` | провести операцію | комірник |
| GET | `/api/movements` | журнал руху (`?product_id=`, `?type=`, `?from=`, `?to=`) | після входу |
| GET | `/api/documents[/<id>]` | документи | після входу |
| GET | `/api/notifications` | сповіщення (`?unread=1`) | менеджер |
| POST | `/api/notifications/<id>/read` | позначити прочитаним | менеджер |
| GET | `/api/reports/stock?date=` | стан складу на дату | менеджер |
| GET | `/api/reports/movements?from=&to=` | динаміка руху товарів | менеджер |
| GET | `/api/reports/valuation` | фінансова оцінка залишків | менеджер |

Приклад проведення відвантаження:
```json
POST /api/movements
{
  "type": "outgoing",
  "partner_id": 1,
  "items": [
    {"product_id": 3, "quantity": 5},
    {"product_id": 7, "quantity": 10}
  ]
}
```

---

## Скриншоти

| Головна панель | Залишки |
|---|---|
| ![Головна](docs/screenshots/dashboard.png) | ![Залишки](docs/screenshots/stock.png) |

| Відвантаження | Накладна |
|---|---|
| ![Операція](docs/screenshots/operation.png) | ![Накладна](docs/screenshots/document.png) |

| Звіти | Адмін-частина |
|---|---|
| ![Звіти](docs/screenshots/reports.png) | ![Адмінка](docs/screenshots/admin.png) |
