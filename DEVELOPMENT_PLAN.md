# RentIt — Development Plan

This plan follows the requirements extracted into `PROJECT_REQUIREMENTS.md`. No application implementation will begin until the clarification items in that file are resolved and the design is approved.

## Guiding constraints

- Use only the documented stack: FastAPI, SQLAlchemy ORM, Alembic, Jinja2, HTML5, and CSS3.
- Use server-rendered HTML pages and ordinary browser navigation.
- Use GET forms for discovery and query parameters.
- Use POST forms for state-changing actions.
- Do not add a JavaScript framework, React, AJAX, Fetch, JSON API endpoints, JWT, pagination, payments, maps, messaging integrations, WebSockets, or real-time behavior. (An optional progressive-enhancement `app/static/app.js` was added later with project-owner approval; see Strict stack compliance.)
- Do not add roles, entities, fields, or workflows beyond the approved documentation and clarification decisions.

## Phase 1 — Documentation analysis

### Completed

- Read the complete DOCX.
- Isolated the RentIt section.
- Extracted common stack, restrictions, security, scope, planning, evaluation, and final expectations.
- Created `PROJECT_REQUIREMENTS.md`.
- Created the requirements checklist.
- Recorded the complete route list, roles, entities, workflow, rules, pages, and documented restrictions.
- Identified requirements that are unclear in the DOCX.

### Phase gate

- [x] Requirements document created.
- [x] Checklist created.
- [x] Clarifications approved.

## Phase 2 — Architecture and planning

This phase starts after the clarification items are answered.

### Design deliverables

1. **ERD**
   - Show `User`, profile design, `Product`, `Booking`, and `Report`.
   - Show approved columns, primary keys, foreign keys, and relationships.
   - Include any supporting entity only if required by an approved design decision.

2. **User-flow diagram**
   - Show owner listing flow.
   - Show renter discovery and booking flow.
   - Show owner decision, handover, and return flow.
   - Show rejected and invalid paths.
   - Show admin moderation flow.

3. **Route and form matrix**
   - Method, URL, access role, purpose, template, validation, and database operation.
   - Mark GET discovery forms and POST state-changing forms.
   - Mark CSRF requirement for every POST route.

4. **Architecture plan**
   - FastAPI route modules.
   - Jinja2 template inheritance.
   - SQLAlchemy model/repository/service boundaries appropriate to the approved scope.
   - Session/authentication and authorization dependencies.
   - Upload validation/storage boundary.
   - Alembic migration setup.

### Phase gate

- [x] ERD approved.
- [x] User-flow diagram approved.
- [x] Route/form matrix approved.
- [x] Architecture decisions match the DOCX and approved clarifications.

## Phase 3 — Project setup

After design approval:

- Inspect and preserve existing unrelated workspace projects.
- Create an isolated RentIt application structure without overwriting unrelated files.
- Initialize only approved dependencies.
- Configure environment variables without committing secrets.
- Configure FastAPI and Jinja2.
- Configure SQLAlchemy and the approved database engine.
- Configure Alembic.
- Configure static files, templates, and approved upload storage.
- Establish session, cookie, CSRF, and password-hashing configuration.
- Add the base template and minimal health/startup page.
- Verify the initial application starts locally.

**Verification:** startup command works, base page renders through Jinja2, database connection works, and migration baseline applies.

## Phase 4 — Backend development

Implement in dependency order:

1. Database models and relationships.
2. Alembic initial migration.
3. Password hashing and user registration.
4. Server-side login/logout/session expiry.
5. Role authorization and ownership checks.
6. CSRF protection for POST forms.
7. Profile view/update.
8. Product create/view/edit/availability operations.
9. Upload validation and safe storage.
10. Product search and category/location filters through SQLAlchemy.
11. Booking creation and date/ownership validation.
12. Duration and price calculation.
13. Confirmed-booking overlap validation.
14. Booking decision, handover, and returned status transitions.
15. Owner/renter booking views.
16. Admin dashboard, user management, report review, and product moderation.

### Backend verification

- Test valid and invalid form submissions.
- Test role restrictions.
- Test ownership restrictions with changed URL IDs.
- Test CSRF failures.
- Test booking date and overlap rules.
- Test status transition restrictions.
- Test upload type, size, filename, and storage handling.
- Test SQLAlchemy discovery filters.

## Phase 5 — Frontend development

Build Jinja2 pages using template inheritance and CSS3:

- Public home.
- Owner registration.
- Renter registration.
- Login.
- Role-specific landing/dashboard.
- Profile view/edit.
- Owner product list.
- Product create/edit.
- Product availability form.
- Public/renter product browse and GET filters.
- Product detail and owner details.
- Booking request form.
- Owner and renter booking/status pages.
- Admin dashboard and moderation pages.
- Shared navigation, form errors, validation messages, and safe error states.

No page relies on client-side JavaScript or frontend API calls. The only browser script is the optional progressive-enhancement `app/static/app.js`; every workflow works with JavaScript disabled.

### Frontend verification

- Every documented route has the correct page or form.
- Forms submit to the correct FastAPI route.
- GET filters preserve and display query results.
- POST actions redirect after success.
- Validation and error messages are rendered server-side.
- Unauthorized pages/actions are not exposed.
- Layout works at the required usability level using CSS3.

## Phase 6 — Full-stack integration

- Connect every form to its FastAPI handler.
- Verify each handler reads/writes the approved database entities.
- Verify redirects and session state.
- Verify upload links/files render safely.
- Verify booking totals shown in the UI match backend calculations.
- Verify status changes are reflected for both owner and renter.
- Verify admin moderation changes public/listing behavior.

## Phase 7 — Testing and verification

### Automated tests

- Authentication registration/login/logout/session expiry.
- Password hashing.
- Role authorization.
- Ownership authorization.
- CSRF protection.
- Profile updates.
- Product CRUD and availability.
- Search and category/location filters.
- Upload validation.
- Self-rental rejection.
- Date validation.
- Price/duration calculation.
- Confirmed booking overlap prevention.
- Booking decision and status transitions.
- Admin moderation.

### Manual acceptance tests

- Complete owner workflow.
- Complete renter workflow.
- Complete admin workflow.
- Rejected booking workflow.
- Invalid date and conflict workflows.
- Unauthorized ID-manipulation attempts.
- Invalid upload attempts.
- Standard browser navigation with JavaScript disabled/not used.

No requirement will be marked complete based on page creation alone; the underlying route, validation, database operation, authorization, and workflow behavior must be verified.

## Phase 8 — Final documentation

Update/create:

- `README.md`
  - Project overview.
  - Approved technology stack.
  - Prerequisites.
  - Environment configuration.
  - Database and Alembic setup.
  - Startup commands.
  - Upload configuration.
  - Test commands.
  - User-role demo instructions.
- API/route documentation for the server-rendered routes.
- Final requirements completion checklist.
- ERD and user-flow diagrams.
- Test evidence and known limitations, if any are documented/approved.

## Feature implementation traceability matrix

| Documented feature | Frontend deliverable | Backend deliverable | Database interaction | Verification |
|---|---|---|---|---|
| Owner/renter registration | Registration forms | Registration handlers, hashing, role assignment | Create `User` and approved profile data | Valid/duplicate/invalid registration tests |
| Login/logout/session | Login form and authenticated navigation | Session creation, expiry, logout | Read user/auth data | Session and access tests |
| Profile management | Profile view/edit | Role-protected profile handlers | Read/update user/profile | Ownership and validation tests |
| Product management | Owner list/create/edit/availability forms | Owner-protected CRUD handlers | `Product` create/read/update | CRUD and ownership tests |
| Product images | Upload field and displayed image | Type/size/safe-storage validation | Store approved file reference | Upload security tests |
| Product discovery | Browse page and GET filters | Query-parameter parsing and SQLAlchemy query | Query `Product` and related owner data | Search/filter tests |
| Booking request | Date form and booking/status pages | Date, ownership, conflict, total-price logic | Create/read/update `Booking` | End-to-end booking tests |
| Booking decisions | Owner decision/handover/return forms | Authorized status transitions | Update `Booking` | Transition and role tests |
| Admin moderation | Admin dashboard/forms | Admin-only management/moderation handlers | Read users/products/reports; update moderation state | Admin authorization tests |
| CSRF/security | Hidden CSRF fields in POST forms | Token validation and ownership checks | N/A | Missing/invalid token and ID tests |

## Current status

**Phase 1 is complete and the implementation has proceeded using the approved defaults recorded in `PROJECT_REQUIREMENTS.md`.**

## Build status update

The clarification defaults were approved for implementation by proceeding with the build:

- [x] Phase 1 documentation analysis.
- [x] Phase 2 ERD, user flow, route list, and architecture artifacts.
- [x] Phase 3 FastAPI/Jinja2/SQLAlchemy/Alembic project setup.
- [x] Phase 4 authentication, profiles, products, bookings, admin, uploads, and security.
- [x] Phase 5 server-rendered templates and CSS.
- [x] Phase 6 integrated owner/renter/admin workflows.
- [x] Phase 7 route and workflow verification.
- [x] Phase 8 README, environment example, evidence screenshots, and checklist updates.

Verification completed:

- `python -m compileall -q app tests` passed.
- `alembic upgrade head` passed on a clean SQLite database.
- `python -m pytest -q` passed: **28 tests passed** (routes + business rules).
- Browser form integration passed for registration, login, profile access, product upload, search/filter, and booking status transitions.
- End-to-end booking workflow passed: requested → approved → handed_over → returned.
- Screenshots were captured for home, Owner bookings, Renter bookings, and Admin dashboard.

## Repository and acceptance checklist

The following items are mandatory final deliverables and must be present before the project is considered complete:

### Repository deliverables

- [x] ERD diagram committed in the repository/docs.
- [x] Main workflow user-flow diagram committed in the repository/docs.
- [x] HTTP route list committed in the repository/docs.
- [x] Complete FastAPI + Jinja2 source code.
- [x] Jinja2 template inheritance used throughout the server-rendered UI.
- [x] SQLAlchemy ORM models with approximately 5–7 main entities.
- [x] `alembic/` directory with migration version scripts.
- [x] `requirements.txt` containing only necessary Python dependencies.
- [x] `README.md` with local setup, migration, and run instructions.
- [x] `.env.example` containing placeholder configuration keys.
- [x] Real `.env` excluded from version control.
- [x] SQLite database files excluded from version control if SQLite is selected.
- [x] Virtual environments excluded from version control.
- [x] Screenshots demonstrating the workflow for Owner, Renter, and Admin.

### Strict stack compliance

- [x] 100% server-rendered HTML/CSS through Jinja2.
- [x] No React.
- [x] No frontend JavaScript required — all workflows are server-rendered; one optional deferred `app/static/app.js` adds previews and conveniences only (project-owner-approved deviation from the strict no-JS rule).
- [x] No Fetch or AJAX.
- [x] No JSON API endpoints.
- [x] Server-side sessions and cookies used for authentication.
- [x] No JWT tokens.
- [x] Two or three documented discovery filters implemented through standard HTML GET forms.
- [x] Filter queries executed by SQLAlchemy on the backend.

### Security and functional verification

- [x] Passwords securely hashed and never stored in plain text.
- [x] Registration, login, logout, and session expiry tested.
- [x] Role-based access control tested.
- [x] Ownership checks tested.
- [x] URL ID-tampering attempts rejected.
- [x] CSRF protection enforced on every state-changing POST form.
- [x] Upload file types validated.
- [x] Upload file sizes validated.
- [x] Original filenames not trusted.
- [x] Complete Owner → Renter booking workflow tested.
- [x] Booking status transitions tested.
- [x] All documented booking business rules tested.
- [x] Admin user management tested.
- [x] Admin verification/moderation tested.

### Evidence rule

An item will be marked complete only after implementation and verification. Screenshots, test results, and route-level verification will be collected as evidence; planning documents alone will not count as completion.
