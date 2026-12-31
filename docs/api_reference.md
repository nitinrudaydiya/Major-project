# LocalFix REST API Reference (`/api/v1`)

## Authentication (`/api/v1/auth`)
- `POST /register/customer` — Register a customer and receive JWT
- `POST /register/provider` — Register a provider (`approval_status=pending`) and receive JWT
- `POST /login` — Authenticate any role and receive JWT
- `POST /forgot-password` — Generate a 30-minute reset token
- `POST /reset-password` — Reset password using token
- `GET /me` — Return current authenticated user summary

## Public Catalog (`/api/v1/categories`, `/api/v1/services`)
- `GET /categories` — List active categories with live service counts
- `GET /services` — Search, filter (`q`, `category_slug`, `min_price`, `max_price`, `min_rating`), sort, and paginate services
- `GET /services/{id}` — Service details with provider profile & images
- `GET /services/{id}/reviews` — Verified visible customer reviews for a service
- `GET /services/highlights/reviews` — Top customer testimonials for homepage
- `POST /services/contact` — Submit Contact Us inquiry

## Customer (`/api/v1/customer` — Role: `customer`)
- `GET /profile`, `PUT /profile`, `POST /profile/avatar`
- `GET /addresses`, `POST /addresses`, `PUT /addresses/{id}`, `DELETE /addresses/{id}`
- `POST /checkout` — Atomic transaction creating booking(s), items, and payment record
- `GET /bookings`, `GET /bookings/{id}`, `POST /bookings/{id}/cancel`
- `POST /reviews` — Submit verified review on completed booking
- `POST /complaints`, `GET /complaints` — File & view support tickets

## Payments (`/api/v1/payments`)
- `GET /config` — Payment test mode configuration
- `POST /test/verify` — Simulate Online Test Mode payment (`success` / `failed`)

## Provider (`/api/v1/provider` — Role: `provider`)
- `GET /profile`, `PUT /profile`, `POST /profile/picture`
- `POST /documents` — Upload ID proof / certificate / license
- `GET /services`, `POST /services`, `POST /services/upload-image`, `PUT /services/{id}`, `DELETE /services/{id}` (requires `approved` status)
- `GET /bookings`, `PATCH /bookings/{id}/status` (`accepted`, `rejected`, `in_progress`, `completed`)
- `GET /earnings`, `GET /reviews`

## Admin (`/api/v1/admin` — Role: `admin`)
- `GET /stats` — Live MySQL KPIs, category revenue breakdown, and monthly report
- `GET /customers`, `PATCH /users/{id}/status`
- `GET /providers`, `PATCH /providers/{id}/approval`
- `GET /categories`, `POST /categories`, `PUT /categories/{id}`, `DELETE /categories/{id}`
- `GET /services`, `PATCH /services/{id}/status`
- `GET /bookings`, `GET /payments`
- `GET /complaints`, `PATCH /complaints/{id}`
- `GET /reviews`, `PATCH /reviews/{id}/visibility`

## AI Chatbot (`/api/v1/chatbot`)
- `GET /suggestions` — Suggested starter questions
- `POST /message` — Send prompt (guest or authenticated), store turn in MySQL, return DB-grounded reply & action links
- `GET /sessions/{session_uuid}` — Load persisted conversation history
- `GET /sessions` — List authenticated user's past chat sessions
