# RentIt Architecture

```mermaid
flowchart TB
    Browser[Browser: HTML5 + CSS3 + standard forms]
    Templates[Jinja2 server-rendered templates]
    FastAPI[FastAPI routes, sessions, CSRF, authorization]
    Rules[Backend validation, pricing, availability, status rules]
    ORM[SQLAlchemy ORM]
    Database[(Relational database)]
    Uploads[Validated local uploads]
    Migrations[Alembic migrations]

    Browser -->|GET / POST| Templates
    Templates --> FastAPI
    FastAPI --> Rules
    Rules --> ORM
    ORM --> Database
    FastAPI --> Uploads
    Migrations --> Database
```

The application intentionally has no frontend JavaScript, JSON API, JWT, WebSockets, payment gateway, or real-time integration. GET forms perform discovery; POST forms perform state changes and redirect after success.
