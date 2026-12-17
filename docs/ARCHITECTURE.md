# RentIt Architecture

```mermaid
flowchart TB
    Browser[Browser: HTML5 + CSS3 + standard forms]
    Templates[Jinja2 server-rendered templates]
    FastAPI[FastAPI routes, sessions, CSRF, authorization]
    Rules[Backend validation, pricing, availability, status rules]
    Assistant[Local Help Assistant: FAQ matcher]
    ORM[SQLAlchemy ORM]
    Database[(Relational database)]
    Uploads[Validated local uploads]
    Migrations[Alembic migrations]

    Browser -->|GET / POST| Templates
    Templates --> FastAPI
    FastAPI --> Rules
    FastAPI --> Assistant
    Rules --> ORM
    ORM --> Database
    FastAPI --> Uploads
    Migrations --> Database
```

The application intentionally has no React or other JavaScript framework, Fetch/AJAX, JSON API, JWT, WebSockets, payment gateway, or real-time integration. GET forms perform discovery; POST forms perform state changes and redirect after success. A single optional progressive-enhancement script (`app/static/app.js`, loaded with `defer`) adds UI conveniences only: live booking-estimate preview, upload preview, password show/hide, filter auto-submit, outside-click/Escape menu closing, a remembered light/dark theme toggle, and opening the floating Help Assistant popup. Every workflow works with JavaScript disabled. Both the light refined lemon-ivory theme and the deep pine dark theme are pure CSS custom properties on `:root` (applied on every page): first visits follow `prefers-color-scheme`, so the matching theme renders even with JavaScript off, and when JavaScript is enabled the toggle in the header or workspace sidebar sets `data-theme` and stores the override in `localStorage`. The Help Assistant at `/help` is rendered server-side from a fixed FAQ guide and local keyword matcher in `app/assistant.py`; it has no external AI, API key, outbound network call, or stored transcripts. With JavaScript enabled, the floating **Need help?** launcher opens a native `<dialog>` popup that lazy-loads `/help?embed=1` in an iframe (hidden on login, register, and help pages); without JavaScript the launcher is a plain link to `/help`.
