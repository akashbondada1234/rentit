# RentIt Acceptance Matrix

This matrix maps the DOCX requirements to the implemented application and verification evidence.

| DOCX requirement | Implementation | Evidence |
|---|---|---|
| Three roles: Owner, Renter, Admin | `User.role`, protected route checks | `tests/test_http_routes.py`, `tests/test_business_rules.py`, role screenshots |
| Registration/login/logout/session expiry | `register`, `login`, `logout`, signed one-hour session cookie | `test_http_routes.py`, browser workflow |
| Password hashing | Argon2id through `pwdlib`; legacy PBKDF2 hashes still verify | `test_passwords_are_hashed_and_verifiable` |
| Profile view/update | `/profile`, `/profile/edit` with ownership of the profile record | Server-rendered profile templates |
| Product listing management | Owner create/edit/availability/deactivate routes | Owner templates, `owned_product()` checks, `test_owner_cannot_edit_or_decide_on_another_owners_records` |
| Product images | Multipart upload, generated filenames, type/size validation | `save_image()`, `test_invalid_and_oversized_uploads_are_rejected` |
| Name/category/location discovery | Home and `/products` GET forms with SQLAlchemy filters | `test_product_discovery_filters`, `test_home_page_exposes_get_discovery_form` |
| Role-specific dashboards | Persistent forest workspace sidebar across every workspace page (dashboard, listings, add/edit listing, bookings, profile, settings); owner dashboard uses stat cards, status tabs, and a booking table with row actions; renter workspace lists bookings | `test_owner_dashboard_has_workspace_sidebar_and_stats`, `test_workspace_sidebar_persists_across_workspace_pages`, `docs/screenshots/` |
| Validation feedback | Flash messages and repopulated form values after server-side errors | `test_validation_errors_preserve_submitted_values` |
| Date and price calculation | Backend date validation, `end - start` rental days, daily price | `test_booking_date_rules`, `test_renter_booking_calculates_days_and_total` |
| Overlap prevention | Confirmed-booking date query at request and approval time | `test_overlapping_confirmed_booking_is_rejected`, `test_second_overlapping_request_cannot_be_approved` |
| Booking status workflow | `pending → approved/rejected → handed_over → returned` | `test_full_booking_workflow`, `test_owner_sees_decision_controls_for_pending_booking`, `test_handover_requires_approved_status`, `test_return_requires_handed_over_status` |
| Admin user/listing management | Admin dashboard, moderation, and user activation routes | `admin.html`, `test_admin_can_moderate_listing`, admin screenshot |
| Reported product review | Authenticated report form and admin report list | `/products/{id}/report`, admin dashboard |
| CSRF protection | Session token on every state-changing form | `test_missing_or_invalid_csrf_is_rejected`, POST route tests |
| Ownership checks | Product and booking owner verification | `owned_product()` and `owner_booking()`; ID-tampering tests |
| Role authorization | `require_user()` on owner, renter, and admin routes | `test_non_admin_cannot_moderate`, `test_renter_cannot_make_booking_decision` |
| Owner cannot rent own product | Renter-only booking route plus owner check | `test_owner_cannot_rent_own_product` |
| Alembic migrations | `0001_initial.py`, `0002_reference_alignment.py`, `0003_listing_rate_unit.py`, `0004_product_created_at.py`, `0005_model_indexes.py` | `alembic upgrade head` |
| Server-rendered frontend | Jinja2 inheritance and normal HTML forms; one optional deferred `app/static/app.js` adds UI conveniences only and all workflows work with JavaScript disabled | `app/templates/`, `app/static/app.js`, `test_progressive_enhancement_hooks_are_present_but_optional` |
| Light/dark theming | One CSS custom-property system for a refined lemon-ivory light theme (#f3f4dc canvas, deep forest chrome, lime accents) and a deep pine dark theme (#0e1d17 canvas, dark surfaces, ivory text, same lime accents) on every page; first visits follow `prefers-color-scheme`, the header/sidebar moon-sun toggle saves an override in `localStorage`, and with JavaScript disabled the toggle is hidden while CSS still follows the system setting | `app/static/style.css`, `app/static/app.js`, `app/templates/base.html`, `app/templates/partials/dash_sidebar.html`, `test_progressive_enhancement_hooks_are_present_but_optional`, `docs/screenshots/` dark set |
| Built-in Help Assistant | Server-rendered `/help` chat-style page with local Python keyword matching (`app/assistant.py`), quick-question chips, suggested page links, and a fallback answer, plus a floating **Need help?** launcher on public/workspace pages that opens a popup card (bottom sheet on mobile) with `/help?embed=1` in an iframe and hides on login/register/help; no external AI, API keys, or network calls | `app/templates/help.html`, `app/assistant.py`, `test_help_assistant_answers_builtin_topics_and_has_fallback`, `test_help_widget_launcher_and_embed_mode`, `docs/screenshots/help-widget.png`, `docs/screenshots/mobile-help-widget.png` |
| Relational model scope | Six entities: `User`, `OwnerProfile`, `RenterProfile`, `Product`, `Booking`, `Report` | `app/models.py`, `docs/ERD.md` |

## Verification commands

```powershell
alembic upgrade head
python -m compileall -q app tests scripts
python -m pytest -q
```

`pytest` covers every documented route (including `/help`, its `?embed=1` widget layout, and the floating launcher) plus the invalid paths listed in section 6 of `PROJECT_REQUIREMENTS.md`: self-rental, past dates, invalid date order, confirmed overlap, ID tampering, non-owner decisions, premature handover, invalid/oversized uploads, missing/invalid CSRF, and non-admin moderation.

The application must also be demonstrated manually for Owner, Renter, and Admin.
