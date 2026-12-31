# LocalFix Architecture Guide

LocalFix follows a clean **layered backend architecture** combined with a modular **Bootstrap 5 + ES6 frontend**:

1. **Routes Layer (`backend/app/api/routes/`)**: Handles HTTP requests, query/body parsing, and returns validated Pydantic response schemas. Contains zero raw SQL.
2. **Dependencies & Security (`backend/app/api/deps.py`, `backend/app/core/security.py`)**: Validates JWT Bearer tokens, verifies `bcrypt` password hashes, and enforces role-based access control (`customer`, `provider`, `admin`).
3. **Service Layer (`backend/app/services/`)**: Implements business workflows, booking status state machines, atomic multi-table checkout transactions, file upload checks, and rating recalculations.
4. **DAO Layer (`backend/app/dao/`)**: Encapsulates all SQLAlchemy 2.x queries, dynamic catalog filters, and live MySQL admin/provider analytics aggregations.
5. **Models & Database Layer (`backend/app/models/`, `backend/app/db/`)**: Defines the 15 normalized MySQL tables (`localfix_db`) and manages per-request database sessions.
6. **AI Chatbot Module (`backend/app/chatbot/`)**: Queries live MySQL categories, services, prices, and authenticated user bookings (`context_builder.py`), calls the configured LLM API via `.env` (`llm_client.py`), and persists sessions/messages in MySQL (`chat_service.py`).
7. **Frontend (`frontend/`)**: Pure HTML5, CSS3, Bootstrap 5, and modular ES6 JavaScript communicating with `/api/v1/*` via `assets/js/api.js`. Reusable navigation, footer, toast alerts, and the floating AI chatbot widget are injected automatically by `assets/js/components.js`.
