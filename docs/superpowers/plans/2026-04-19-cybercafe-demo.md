# Cybercafe Demo Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a locally runnable single-store cybercafe management demo with Flask, SQLite, role-based login, member check-in/check-out, realtime per-minute billing, and cashier/admin web pages.

**Architecture:** Use a Flask application factory with SQLAlchemy models, service helpers for billing/session workflows, server-rendered templates for the admin and cashier UI, and pytest integration tests through Flask's test client. Seed default users, members, and computers during app initialization so the demo can be used immediately after setup.

**Tech Stack:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Werkzeug password hashing, SQLite, Jinja2, Bootstrap, pytest

---

### Task 1: Scaffold the application and failing smoke tests

**Files:**
- Create: `app.py`
- Create: `config.py`
- Create: `requirements.txt`
- Create: `cybercafe/__init__.py`
- Create: `cybercafe/extensions.py`
- Create: `tests/conftest.py`
- Create: `tests/test_app_smoke.py`

- [ ] **Step 1: Write the failing smoke tests**

```python
def test_login_page_loads(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert "网吧管理系统".encode("utf-8") in response.data


def test_home_redirects_to_login_when_logged_out(client):
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_app_smoke.py -v`
Expected: FAIL because the Flask app and routes do not exist yet.

- [ ] **Step 3: Write minimal implementation**

```python
def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object("config.Config")
    if test_config:
        app.config.update(test_config)

    @app.route("/")
    def index():
        return redirect(url_for("auth.login"))

    @app.route("/login")
    def login():
        return render_template("auth/login.html")

    return app
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_app_smoke.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app.py config.py requirements.txt cybercafe/__init__.py cybercafe/extensions.py tests/conftest.py tests/test_app_smoke.py
git commit -m "feat: scaffold flask cybercafe demo"
```

### Task 2: Implement authentication and role access control with TDD

**Files:**
- Create: `cybercafe/models.py`
- Create: `cybercafe/auth.py`
- Create: `cybercafe/decorators.py`
- Create: `templates/auth/login.html`
- Modify: `cybercafe/__init__.py`
- Test: `tests/test_auth.py`

- [ ] **Step 1: Write the failing auth tests**

```python
def test_cashier_can_login(client):
    response = client.post(
        "/login",
        data={"username": "cashier", "password": "cashier123"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "前台工作台".encode("utf-8") in response.data


def test_cashier_cannot_open_admin_user_page(client):
    client.post("/login", data={"username": "cashier", "password": "cashier123"})
    response = client.get("/admin/users")
    assert response.status_code == 403
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_auth.py -v`
Expected: FAIL because users, login handling, and role checks are missing.

- [ ] **Step 3: Write minimal implementation**

```python
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form["username"]).first()
        if user and check_password_hash(user.password_hash, request.form["password"]):
            login_user(user)
            return redirect(url_for("cashier.dashboard"))
    return render_template("auth/login.html")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_auth.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add cybercafe/models.py cybercafe/auth.py cybercafe/decorators.py templates/auth/login.html tests/test_auth.py
git commit -m "feat: add login and role access control"
```

### Task 3: Add core business models, seed data, and dashboard summary tests

**Files:**
- Create: `cybercafe/seeds.py`
- Create: `cybercafe/admin.py`
- Create: `templates/layout.html`
- Create: `templates/admin/dashboard.html`
- Modify: `cybercafe/models.py`
- Modify: `cybercafe/__init__.py`
- Test: `tests/test_dashboard.py`

- [ ] **Step 1: Write the failing dashboard test**

```python
def test_admin_dashboard_shows_seed_summary(client):
    client.post("/login", data={"username": "admin", "password": "admin123"})
    response = client.get("/admin/dashboard")
    assert response.status_code == 200
    assert "今日营业额".encode("utf-8") in response.data
    assert "当前在机人数".encode("utf-8") in response.data
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_dashboard.py -v`
Expected: FAIL because dashboard data and seed fixtures do not exist.

- [ ] **Step 3: Write minimal implementation**

```python
def seed_demo_data():
    create_default_users()
    create_default_members()
    create_default_computers()


@admin_bp.route("/dashboard")
@roles_required("admin")
def dashboard():
    stats = build_dashboard_stats()
    return render_template("admin/dashboard.html", stats=stats)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_dashboard.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add cybercafe/seeds.py cybercafe/admin.py templates/layout.html templates/admin/dashboard.html tests/test_dashboard.py
git commit -m "feat: add dashboard and demo seed data"
```

### Task 4: Implement member search and computer management with tests

**Files:**
- Create: `templates/admin/members.html`
- Create: `templates/admin/computers.html`
- Modify: `cybercafe/admin.py`
- Test: `tests/test_member_and_computer_management.py`

- [ ] **Step 1: Write the failing management tests**

```python
def test_admin_can_search_member_by_phone(client):
    client.post("/login", data={"username": "admin", "password": "admin123"})
    response = client.get("/admin/members?keyword=13800000001")
    assert response.status_code == 200
    assert "张三".encode("utf-8") in response.data


def test_admin_can_mark_computer_faulty(client):
    client.post("/login", data={"username": "admin", "password": "admin123"})
    response = client.post("/admin/computers/1/status", data={"status": "fault"}, follow_redirects=True)
    assert response.status_code == 200
    assert "故障".encode("utf-8") in response.data
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_member_and_computer_management.py -v`
Expected: FAIL because member search and computer status update routes do not exist.

- [ ] **Step 3: Write minimal implementation**

```python
@admin_bp.route("/members")
@roles_required("admin")
def members():
    keyword = request.args.get("keyword", "").strip()
    query = Member.query
    if keyword:
        query = query.filter(
            db.or_(Member.phone.contains(keyword), Member.card_number.contains(keyword))
        )
    return render_template("admin/members.html", members=query.all(), keyword=keyword)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_member_and_computer_management.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add cybercafe/admin.py templates/admin/members.html templates/admin/computers.html tests/test_member_and_computer_management.py
git commit -m "feat: add member lookup and computer management"
```

### Task 5: Implement cashier check-in workflow with TDD

**Files:**
- Create: `cybercafe/services.py`
- Create: `cybercafe/cashier.py`
- Create: `templates/cashier/dashboard.html`
- Modify: `cybercafe/models.py`
- Test: `tests/test_checkin.py`

- [ ] **Step 1: Write the failing check-in tests**

```python
def test_cashier_can_start_session_for_idle_computer(client, app):
    client.post("/login", data={"username": "cashier", "password": "cashier123"})
    response = client.post(
        "/cashier/checkin",
        data={"member_keyword": "13800000001", "computer_id": "1"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "正在上机".encode("utf-8") in response.data

    with app.app_context():
        session = SessionRecord.query.filter_by(status="active").first()
        assert session is not None
        assert session.computer.status == "busy"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_checkin.py -v`
Expected: FAIL because session creation workflow is missing.

- [ ] **Step 3: Write minimal implementation**

```python
def start_session(member, computer, operator):
    if computer.status != "idle":
        raise ValueError("computer_unavailable")

    record = SessionRecord(
        member=member,
        computer=computer,
        status="active",
        start_time=datetime.utcnow(),
        started_by=operator.id,
    )
    computer.status = "busy"
    db.session.add(record)
    db.session.commit()
    return record
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_checkin.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add cybercafe/services.py cybercafe/cashier.py templates/cashier/dashboard.html tests/test_checkin.py
git commit -m "feat: add cashier check-in workflow"
```

### Task 6: Implement realtime billing and checkout flow with TDD

**Files:**
- Create: `templates/cashier/checkout.html`
- Modify: `cybercafe/services.py`
- Modify: `cybercafe/cashier.py`
- Modify: `cybercafe/models.py`
- Test: `tests/test_checkout.py`

- [ ] **Step 1: Write the failing checkout tests**

```python
def test_checkout_deducts_member_balance_and_releases_computer(client, app):
    client.post("/login", data={"username": "cashier", "password": "cashier123"})
    client.post("/cashier/checkin", data={"member_keyword": "13800000001", "computer_id": "1"})

    with app.app_context():
        session = SessionRecord.query.filter_by(status="active").first()
        session.start_time = datetime.utcnow() - timedelta(minutes=90)
        db.session.commit()

    response = client.post("/cashier/checkout/1", follow_redirects=True)
    assert response.status_code == 200
    assert "已结算".encode("utf-8") in response.data

    with app.app_context():
        member = Member.query.filter_by(phone="13800000001").first()
        computer = Computer.query.get(1)
        session = SessionRecord.query.get(1)
        assert round(session.amount_due, 2) == 12.00
        assert round(member.balance, 2) == 88.00
        assert computer.status == "idle"
        assert session.status == "completed"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_checkout.py -v`
Expected: FAIL because billing and checkout are not implemented.

- [ ] **Step 3: Write minimal implementation**

```python
def calculate_amount(start_time, hourly_rate, end_time=None):
    end_time = end_time or datetime.utcnow()
    minutes = max(math.ceil((end_time - start_time).total_seconds() / 60), 1)
    return round((Decimal(minutes) / Decimal("60")) * hourly_rate, 2)


def finish_session(record, operator):
    amount_due = calculate_amount(record.start_time, record.computer.hourly_rate)
    if record.member.balance < amount_due:
        raise ValueError("insufficient_balance")

    record.member.balance -= amount_due
    record.amount_due = amount_due
    record.end_time = datetime.utcnow()
    record.status = "completed"
    record.ended_by = operator.id
    record.computer.status = "idle"
    db.session.commit()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_checkout.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add cybercafe/services.py cybercafe/cashier.py templates/cashier/checkout.html tests/test_checkout.py
git commit -m "feat: add realtime billing and checkout flow"
```

### Task 7: Add recharge flow, order history, and report pages with tests

**Files:**
- Create: `templates/admin/reports.html`
- Create: `templates/admin/orders.html`
- Modify: `cybercafe/admin.py`
- Modify: `cybercafe/cashier.py`
- Modify: `cybercafe/services.py`
- Test: `tests/test_recharge_and_reports.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_cashier_can_recharge_member_balance(client, app):
    client.post("/login", data={"username": "cashier", "password": "cashier123"})
    response = client.post("/cashier/recharge", data={"member_id": "1", "amount": "50"}, follow_redirects=True)
    assert response.status_code == 200

    with app.app_context():
        member = Member.query.get(1)
        assert round(member.balance, 2) == 150.00


def test_admin_reports_page_loads(client):
    client.post("/login", data={"username": "admin", "password": "admin123"})
    response = client.get("/admin/reports")
    assert response.status_code == 200
    assert "营业统计".encode("utf-8") in response.data
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_recharge_and_reports.py -v`
Expected: FAIL because recharge flow and report page are missing.

- [ ] **Step 3: Write minimal implementation**

```python
def recharge_member(member, amount, operator, note="前台充值"):
    member.balance += amount
    db.session.add(RechargeRecord(member=member, amount=amount, operator_id=operator.id, note=note))
    db.session.commit()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/test_recharge_and_reports.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add cybercafe/admin.py cybercafe/cashier.py cybercafe/services.py templates/admin/reports.html templates/admin/orders.html tests/test_recharge_and_reports.py
git commit -m "feat: add recharge and reports"
```

### Task 8: Final polish, documentation, and full verification

**Files:**
- Create: `README.md`
- Create: `static/css/site.css`
- Modify: `templates/layout.html`
- Test: `tests/test_end_to_end_demo.py`

- [ ] **Step 1: Write the failing end-to-end demo test**

```python
def test_full_cashier_flow(client):
    login = client.post("/login", data={"username": "cashier", "password": "cashier123"}, follow_redirects=True)
    assert login.status_code == 200

    checkin = client.post("/cashier/checkin", data={"member_keyword": "13800000001", "computer_id": "1"}, follow_redirects=True)
    assert "正在上机".encode("utf-8") in checkin.data

    session_page = client.get("/cashier")
    assert "当前在机".encode("utf-8") in session_page.data
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_end_to_end_demo.py -v`
Expected: FAIL until the final UI and routes are fully connected.

- [ ] **Step 3: Write minimal implementation**

```python
@cashier_bp.route("/")
@roles_required("admin", "cashier")
def dashboard():
    sessions = SessionRecord.query.filter_by(status="active").all()
    return render_template("cashier/dashboard.html", sessions=sessions, ...)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest -v`
Expected: PASS with all tests green.

- [ ] **Step 5: Commit**

```bash
git add README.md static/css/site.css templates/layout.html tests/test_end_to_end_demo.py
git commit -m "feat: polish cybercafe demo and docs"
```
