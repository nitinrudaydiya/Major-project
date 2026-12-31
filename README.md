# LOCALFIX — Full-Stack Home Services Booking Marketplace

LocalFix is an original, production-quality, dynamic home services marketplace built with **FastAPI**, **SQLAlchemy 2.x**, **MySQL (`localfix_db`)**, **Bootstrap 5**, **Vanilla ES6 JavaScript**, **JWT RBAC Authentication**, **Payment Test Mode + Cash on Delivery**, and an **AI Concierge Chatbot** grounded in live database records.

---

## Key Features

- **14 Dynamic Service Categories (MySQL-backed):** AC repair and servicing, Electrician, Plumbing, Carpentry, Bathroom cleaning, Kitchen cleaning, Full home cleaning, Sofa cleaning, Pest control, Men's salon, Women's salon, Massage and spa, Appliance repair, and Home painting.
- **Customer Experience:** Registration, Login, Forgot/Reset Password, Profile & Avatar upload, Saved Addresses CRUD, Search & Filters, Service Detail & Reviews, Cart, Scheduled Checkout, Online Payment (Test Mode) & Cash on Delivery, Live Booking Tracking, Cancellation, Verified Reviews, and Support Complaints.
- **Service Provider Panel:** Partner Registration, Profile & Picture Upload, Verification Document Uploads, Admin Approval Gate, Service & Pricing CRUD, Job Accept/Reject/Start/Complete workflow, Earnings & Rating Summary.
- **Admin Control Center:** Live MySQL KPIs, Category & Monthly Revenue Analytics, Provider Approval/Rejection, Customer Account Activation/Suspension, Category & Service Management, Bookings & Payments Monitoring, Complaint Resolution, and Review Moderation.
- **AI Chatbot Concierge:** Floating chat drawer with welcome message, suggested questions, typing indicator, MySQL-persisted conversation history (`chat_sessions`, `chat_messages`), live catalog/price grounding, and authenticated booking status lookup.

---

## Project Structure

```text
localfix/
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
├── README.md
├── backend/
│   ├── app/
│   │   ├── main.py             # FastAPI entrypoint & static mounts
│   │   ├── core/               # Settings, JWT/bcrypt security, exception handlers
│   │   ├── db/                 # Engine, SessionLocal, DeclarativeBase, seed.py
│   │   ├── models/             # 15 normalized SQLAlchemy ORM models
│   │   ├── schemas/            # Pydantic v2 request/response validation
│   │   ├── dao/                # Repository queries & SQL aggregations
│   │   ├── services/           # Business rules & atomic transactions
│   │   ├── chatbot/            # DB context builder, LLM API client, chat history
│   │   └── api/                # RBAC dependencies & REST routers (/api/v1)
│   ├── scripts/
│   │   └── init_db.py          # Creates localfix_db, 15 tables & seeds starter data
│   └── uploads/                # Local file uploads (avatars, documents, services)
├── frontend/
│   ├── index.html, services.html, service-detail.html, cart.html, checkout.html
│   ├── bookings.html, profile.html, login.html, register.html, about.html, contact.html
│   ├── provider/ (register.html, dashboard.html)
│   ├── admin/ (dashboard.html)
│   └── assets/ (css/styles.css, js/, images/)
├── tests/                      # Automated pytest suite
└── docs/                       # Architecture, schema & API documentation
```

---

## Quickest Way to Run (1 Step)

Double-click **`start_localfix.bat`** in `C:\Users\ni3pa\.gemini\antigravity\scratch\localfix`, **or** run one command in PowerShell:

```powershell
cd C:\Users\ni3pa\.gemini\antigravity\scratch\localfix
python run.py
```

That single command automatically:
1. Uses `.venv` (no `ModuleNotFoundError` even if launched with global `python`).
2. Creates `.env` from `.env.example` if missing.
3. Connects to MySQL `localfix_db` (or automatically falls back to local `localfix.db` if `DB_PASSWORD` is not configured yet), creates all **15 tables**, and seeds all **14 categories** & **28 services**.
4. Starts the full-stack server at **http://127.0.0.1:8000/index.html** (Swagger docs: **http://127.0.0.1:8000/docs**).

### Switching to MySQL Anytime
Open `.env`, set `DB_PASSWORD=your_mysql_root_password`, and restart `python run.py` (or run `.\.venv\Scripts\python.exe backend\scripts\init_db.py`).

### Running Tests
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

---

## Seeded Demo Accounts

| Role | Email | Password | Portal |
|---|---|---|---|
| **Customer** | `customer@localfix.com` | `Customer@123` | `/index.html`, `/bookings.html` |
| **Provider (Approved)** | `cooltech@localfix.com` | `Provider@123` | `/provider/dashboard.html` |
| **Admin** | `admin@localfix.com` | `Admin@123` | `/admin/dashboard.html` |

---

## Documentation
- [System Architecture](docs/architecture.md)
- [MySQL Database Schema (15 Tables)](docs/database_schema.md)
- [REST API Reference](docs/api_reference.md)
