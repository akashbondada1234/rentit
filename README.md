# RentIt — Product Rental Marketplace

Server-rendered RentIt marketplace built with FastAPI, Jinja2, SQLAlchemy, and Alembic.

## Requirements

- Python 3.11+

## Setup

```powershell
cd rentit
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` before running. The default database is SQLite. The first application startup creates the configured admin account if it does not exist.

## Database

```powershell
alembic upgrade head
```

Schema changes must be added as Alembic migrations.

For a varied local demonstration catalog with twelve products, demo bookings, and local image assets (run after migrating the database):

```powershell
python -m scripts.seed_demo
```

The demo catalog uses locally stored real-life product photographs in
`app/static/catalog/photos/`. The seed also creates the demo accounts if they
are missing. Review the source/license requirements for any public deployment
and replace the photographs with approved owner uploads where needed.

### Demo accounts

| Role | Email | Password |
|---|---|---|
| Owner | `demo-owner@example.com` | `password123` |
| Renter | `demo-renter@example.com` | `password123` |
| Admin | value of `ADMIN_EMAIL` (default `admin@example.com`) | value of `ADMIN_PASSWORD` (default `change-this-password`) |

Change the admin password in `.env` before any real deployment.

## Run

```powershell
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`.

## Documented route groups

- Public home, registration, login, and product discovery
- Public Help Assistant at `/help` (chat-style page with local keyword-matched answers), plus a floating **Need help?** launcher on public and workspace pages that opens the assistant in a popup card (hidden on login, register, and help pages)
- Owner product management and availability
- Renter booking requests
- Owner booking decisions, handover, and return
- Admin user/listing moderation

All pages are rendered by Jinja2. Search uses GET forms and query parameters. State changes use CSRF-protected POST forms. One small optional progressive-enhancement script (`app/static/app.js`, loaded with `defer`) adds UI conveniences only: live booking-estimate preview, image-upload preview, password show/hide, filter auto-submit, menu close on outside click/Escape, a remembered light/dark theme toggle, and opening the floating Help Assistant popup (a native dialog that lazy-loads `/help?embed=1` in an iframe). The launcher is a normal link to `/help`, so every workflow and the Help Assistant still work with JavaScript disabled. Both the refined lemon-ivory light theme and the deep pine dark theme are pure CSS custom properties used on every page: first visits follow the device's `prefers-color-scheme` (a moon/sun toggle in the header, and **Theme** in the workspace sidebar, saves a manual override in `localStorage`), and with JavaScript disabled the toggle stays hidden while the site still follows the system setting. There is no React, Fetch/AJAX, JSON API, or JWT. The Help Assistant at `/help` is a server-rendered GET page powered by a local Python keyword matcher (`app/assistant.py`): it uses no external AI service, API key, or outbound network call, stores no transcripts, and works with JavaScript disabled.

## Demo workflow

1. Register an owner and create a product.
2. Register a renter, filter products, and request a date range.
3. Log in as the owner and approve, hand over, and mark the booking returned.
4. Log in with the configured admin account and review users/listings.
5. Click the floating **Need help?** launcher for the popup assistant, or open **Help** (`/help`) for the full page, and ask about bookings, pricing, overlapping dates, uploads, or admin tools.

## Planning and evidence

- `PROJECT_REQUIREMENTS.md` — DOCX-traceable requirements and checklist
- `DEVELOPMENT_PLAN.md` — implementation and verification plan
- `docs/ERD.md` — entity relationship diagram
- `docs/ARCHITECTURE.md` — three-tier architecture diagram
- `docs/USER_FLOW.md` — successful and invalid workflow diagram
- `docs/ROUTES.md` — HTTP route matrix
- `docs/ACCEPTANCE_MATRIX.md` — DOCX requirement-to-implementation evidence
- `docs/HANDBOOK_ALIGNMENT.md` — section-by-section cross-check against the live handbook
- `docs/DEMO.md` — scripted end-to-end evaluation walkthrough
- `docs/VIDEO_WALKTHROUGH_SCRIPT.md` — recording-ready video walkthrough script with timings, narration, clicks and a short-cut edit
- `docs/SUBMISSION_KIT.md` — LinkedIn caption and copy-paste submission link block
- `docs/screenshots/` — public, Owner, Renter, and Admin workflow evidence in light and dark themes (see `docs/screenshots/README.md`)

## Tests

```powershell
python -m pytest -q
```

The suite covers all documented routes plus the required invalid paths: self-rental, past dates, invalid date order, confirmed overlap (including re-check at approval), URL ID tampering, non-owner decisions, premature handover/return, invalid and oversized uploads, missing/invalid CSRF, and non-admin moderation. It also verifies the complete pending → approved → handed over → returned workflow, the progressive-enhancement hooks (optional `app.js`, theme-toggle markup, and light/dark CSS selectors), and the built-in Help Assistant (default page, topic answers, quick questions, fallback, floating launcher visibility, popup embed mode, and escaped answer links).
