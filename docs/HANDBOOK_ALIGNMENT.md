# RentIt Handbook Alignment

Cross-check of the live handbook at <https://rentit-64.netlify.app/> against this implementation.

Status: **all mandatory workflow, security, data, route, page, and submission requirements are satisfied.** Naming and optional-field choices permitted by the handbook are listed under deliberate deviations.

| Handbook section | Requirement | Implementation / evidence |
|---|---|---|
| 01 Overview | Peer-to-peer product rental marketplace with owner approval, handover, and return | Implemented across `app/main.py`, `app/models.py`, and the templates |
| 02 Problem & solution | Coordinate listings and requests; no payment processing | No payment, deposit, wallet, or refund code exists |
| 03 Scope & constraints | Only authentication, profiles, listings, uploads, GET filters, bookings, decisions, handover/return, admin | No React, AJAX, Fetch, JSON API, JWT, pagination, user-to-user chat, delivery, maps, email/SMS, WebSockets, or payments. One optional deferred `app/static/app.js` adds UI conveniences only; the full workflow works with JS disabled (see deviation 6). A built-in Help Assistant at `/help` answers FAQ questions using local keyword matching only — no external AI or messaging integration (see deviation 7) |
| 04 Roles | Owner, Renter, Admin with role and ownership checks | `User.role`, `require_user()`, `owned_product()`, `owner_booking()`; role tests |
| 05 Modules | Auth/profile, listing management, discovery, booking, handover/return, admin | All six modules implemented and tested |
| 06 Workflow | Pending → Approved/Rejected → Handed Over → Returned | Canonical stored statuses `pending`, `approved`, `rejected`, `handed_over`, `returned`; `test_full_booking_workflow` |
| 07 Business rules | All 11 rules | Each rule is enforced in backend code and covered by `tests/test_business_rules.py` (see table below) |
| 08 Data model | User, Owner/Renter profile, Listing, Booking, optional BookingEvent | Six entities; `BookingEvent` intentionally omitted because the handbook marks it optional |
| 09 Architecture | Three-tier presentation/application/data design | `docs/ARCHITECTURE.md` |
| 10 Routes | Role-protected, form-based route set | `docs/ROUTES.md`; handbook route-name mapping below |
| 11 Pages | Home/discover, details, auth, renter dashboard, booking request, owner dashboard, create/edit, booking review, admin | All pages exist; evidence in `docs/screenshots/` |
| 12 Security | Hashing, sessions/cookies, CSRF, ownership, validation, safe SQL, safe uploads, no leaked hashes | Argon2id, signed session cookies, CSRF on every POST, generated upload names, SQLAlchemy expressions |
| 13 Folder structure | Suggested organization | Simplified structure noted under deviations |
| 14 Roadmap | Eight phases completed | `DEVELOPMENT_PLAN.md` |
| 15 Testing | Authentication, listings, booking logic, security checks | 39 automated tests; invalid paths from the DOCX plus handbook checklist |
| 16 UI/UX | Consistent visual language, clear feedback, labels, accessibility | Shared `base.html` + `style.css` with desktop and mobile layouts; role-aware header (Home, Browse Listings, My Bookings, My Listings) and a native `<details>` workspace menu on the RentIt logo (Dashboard, Listings, Bookings, Add Listing, My Profile, Settings, Logout); a persistent forest workspace sidebar (Dashboard, My Listings/Browse Listings, Bookings, Add Listing, My Profile, Settings, Logout) shared by every workspace page via `workspace.html`; required fields labelled; server-side flash messages; submitted values preserved after validation errors; built-in Help Assistant at `/help` with a chat-style transcript, quick-question chips, suggested links, and fallback, plus a floating **Need help?** launcher on public/workspace pages that opens the assistant in a popup card (bottom sheet on mobile) |
| 17 Evaluation | Auth 15, listings 15, discovery 10, bookings 25, availability 15, lifecycle 10, quality 10 | All weighted areas implemented; see `docs/ACCEPTANCE_MATRIX.md` |
| 18 Submission | Source, models, migrations, env example, requirements, README, role flows/credentials, screenshots, ERD/architecture/user-flow, overlap and authorization test evidence, lifecycle demo | All present; see final checklist below |

## Business-rule traceability

| Handbook rule | Implementation | Test |
|---|---|---|
| Owners cannot rent their own products | Renter-only booking route + owner comparison | `test_owner_cannot_rent_own_product` |
| No overlapping confirmed bookings | `overlap_exists()` uses exclusive end dates | `test_overlapping_confirmed_booking_is_rejected` |
| Pending requests are not confirmed | Confirmed set is only `approved` / `handed_over` | `test_second_overlapping_request_cannot_be_approved` |
| Only approved bookings can be handed over | Status guard in `handover()` | `test_handover_requires_approved_status` |
| Return follows handover | Status guard in `returned()` | `test_return_requires_handed_over_status` |
| Validate date ranges | `parse_dates()` rejects past dates and `end <= start` | `test_booking_date_rules`, `test_past_start_date_is_rejected`, `test_end_date_must_be_after_start_date` |
| Price calculated on the server | `daily_price × (end - start).days` | `test_renter_booking_calculates_days_and_total` |
| Protect listing ownership | `owned_product()` | `test_owner_cannot_edit_or_decide_on_another_owners_records` |
| Protect booking visibility | Renter/owner scoped queries in `/bookings` | Role tests and manual role screenshots |
| Re-check availability at approval | Transactional `db.begin()` plus overlap query | `test_second_overlapping_request_cannot_be_approved` |
| Validate uploads | Extension + MIME + 5 MB limit + generated filename | `test_invalid_and_oversized_uploads_are_rejected` |

## Route-name mapping

The handbook states that route names are planning examples. The implemented names preserve role boundaries and form behavior:

| Handbook example | Implemented route |
|---|---|
| `/listings` | `/products` |
| `/listings/{listing_id}` | `/products/{product_id}` |
| `/owner/listings/create` | `/owner/products/new` |
| `/owner/listings/{id}/edit` | `/owner/products/{product_id}/edit` |
| `/owner/listings/{id}/deactivate` | `/owner/products/{product_id}/deactivate` |
| `/listings/{id}/book` | `/products/{product_id}/book` |
| `/renter/bookings`, `/owner/bookings` | `/bookings` (scoped by role) |
| `/owner/bookings/{id}/approve` and `/reject` | `/bookings/{booking_id}/decision` (`decision=approved` / `rejected`) |
| `/owner/bookings/{id}/handover` | `/bookings/{booking_id}/handover` |
| `/owner/bookings/{id}/return` | `/bookings/{booking_id}/returned` |
| `/admin`, `/admin/users`, `/admin/listings` | `/admin` (users, listings, and reports on one dashboard) |

## Deliberate deviations and design notes

1. **Entity and field names:** `Product` with `daily_price`, `rental_days`, and `created_at` is used instead of `Listing` with `rental_rate`, `rental_duration`, and `requested_at`. The handbook explicitly allows naming adjustments.
2. **`BookingEvent`:** omitted because the handbook marks it as optional; `Booking.status` plus timestamps cover the required lifecycle.
3. **Profile fields:** `OwnerProfile` / `RenterProfile` store phone, location, and owner bio. Optional profile images are not implemented; the handbook only suggests them.
4. **Folder structure:** route handlers and reusable helpers live in `app/main.py`, and all models live in `app/models.py`, matching the DOCX instruction that models be defined in `models.py`. The handbook's `routers/` and `services/` split is a suggestion, not a requirement.
5. **Visual system:** the interface follows the reference mockups page-for-page: split discovery hero with a photo collage, boxed five-field "Find Items to Rent" search, "Available Listings" five-column card grid with category pill / price line / View Details, dashboard sidebar with stat cards and tabbed bookings, and a dedicated two-column "Request a Booking" page (`/products/{id}/book`) with product summary, Booking Details form, Booking States and per-item history. It uses the "Atelier" design system with a refined lemon-ivory canvas (#f3f4dc) on every page, ivory cards, deep forest navigation, sidebar, and footer, lime accents kept to buttons, tags and active states, Instrument Serif display headings with Inter UI (product cards use bold sans-serif titles and dark sans descriptions matching the mockup), editorial product detail, and a split ivory/forest auth panel. Orange and navy are not used. A matching dark theme swaps the same variables to a deep pine canvas (#0e1d17), layered dark surfaces (#16291f / #1c3327), ivory text, and the same lime accent for buttons, tags and active states; first visits follow the device's `prefers-color-scheme`, and a small moon/sun toggle in the header (and **Theme** beside Logout in the workspace sidebar) overrides and remembers the choice in `localStorage` (hidden when JavaScript is off, where pure CSS still follows the system setting). Desktop, 390 px mobile, and dark-mode captures are in `docs/screenshots/`.
6. **Optional progressive-enhancement JavaScript (approved deviation):** the strict stack rule prohibits frontend JavaScript, and the whole application is server-rendered HTML/CSS with Jinja2. At the project owner's request, one small deferred script (`app/static/app.js`) was added for convenience only: live booking duration/total preview (the server still recalculates on submit), listing image preview and client-side type/size hint, password show/hide, auto-submit for discovery `select` filters, closing header menus on outside click/Escape, remembering an optional light/dark theme override (first visits follow the system setting, and pure CSS alone still follows the system with JavaScript disabled), and opening the floating Help Assistant popup (a native `<dialog>` that lazy-loads `/help?embed=1`; the launcher remains a plain `/help` link without JavaScript). There are no inline scripts, frameworks, Fetch/AJAX calls, or JSON endpoints; every workflow remains fully functional with JavaScript disabled.
7. **Built-in Help Assistant (not external AI or user chat):** `/help` is a server-rendered help page with a chat-style transcript powered by a small local keyword matcher (`app/assistant.py`) over a fixed RentIt help guide. It offers quick-question chips, suggested page links, and a fallback answer, and uses a plain GET form that works with JavaScript disabled. A floating **Need help?** launcher on public and workspace pages opens the same assistant in a popup card (bottom sheet on mobile) using a native `<dialog>` and an iframe of `/help?embed=1`; it is hidden on login, register, and help pages. It makes no external AI or network calls, uses no API key, stores no transcripts, and adds no JSON endpoint, WebSocket, or user-to-user messaging. It is a self-service help/FAQ feature, not the prohibited real-time chat integration.

## Final-submission checklist

- [x] Complete source code with clean structure
- [x] Database models and five Alembic migrations
- [x] `.env.example` with no real secrets
- [x] `requirements.txt`
- [x] README with setup, migration, run, and demo credentials
- [x] Working Owner, Renter, and Admin flows
- [x] Screenshots of discovery, listing details, owner dashboard, booking request/review, and admin
- [x] ERD, architecture, and user-flow diagrams
- [x] Test evidence for overlap prevention and role/ownership restrictions
- [x] Complete rental-lifecycle test and demonstration guide (`docs/DEMO.md`)

Verification command:

```powershell
python -m pytest -q
```

Expected result: **39 passed**.
