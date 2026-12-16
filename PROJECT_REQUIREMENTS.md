# RentIt — Project Requirements

**Source of truth:** `Batch_64_Full_Stack_Projects.docx`, section **“4. RentIt — Product Rental Marketplace”**, together with the document-wide requirements in **“Technology stack”**, **“Important implementation restrictions”**, **“How every project must work”**, **“Expected project size”**, **“Project planning and submission requirements”**, **“Evaluation criteria”**, and **“Final expectations”**.

This file records documented requirements only. It does not add product features or make implementation decisions where the source document is silent.

## 1. Project overview

RentIt is a peer-to-peer rental marketplace. Owners list products such as cameras, gaming consoles, bicycles, musical instruments, or projectors. Renters discover products and request them for a date range. Owners approve or reject booking requests.

## 2. Project objectives

The application must be a complete, secure, server-rendered web application that demonstrates:

- Authentication and session management.
- Role-based authorization.
- Profiles and ownership checks.
- Product listing CRUD and discovery.
- A complete rental booking workflow with status changes.
- File upload with validation.
- SQLAlchemy ORM relationships and database CRUD.
- Basic administrator moderation.
- Secure, documented local setup.

The goal is a complete application that correctly implements the business rules and workflow, not the largest possible application.

## 3. User roles

| Role | Documented responsibilities |
|---|---|
| Owner | List products, manage availability, and process rental requests. |
| Renter | Browse products, submit booking requests, and track rental status. |
| Admin | Manage users, review reported products, and moderate listings. |

The application must support the three roles above and must not introduce additional roles.

## 4. Functional requirements

### 4.1 Authentication and profiles

- Separate owner and renter registration.
- Login and logout.
- Password hashing; passwords must never be stored in plain text.
- Server-side session persistence and session expiry.
- Role-based authorization.
- Users can view and update their own profile information.
- Protected routes must check the logged-in user’s role.

### 4.2 Product listing management

- Owners publish product listings.
- A product listing contains:
  - Image(s), as required by the product listing and file-handling requirements.
  - Name.
  - Category.
  - Description.
  - Daily price.
  - Pickup location.
  - Condition.
  - Availability.
- Owners can view their own product listings.
- Owners can edit their own listings.
- Owners can update product availability.
- Only the product owner can manage that listing.
- Admin can moderate listings.

### 4.3 Product discovery

- Public/renter product browsing.
- Search by product name.
- Filter by category.
- Filter by location.
- View product details.
- View owner details.
- Discovery must use normal HTML GET forms and query parameters.
- Filtering must be implemented with SQLAlchemy database queries.
- No pagination is required.

### 4.4 Rental booking

- Renters choose a start date and end date.
- The application calculates rental duration.
- The application calculates total price using rental days and daily price.
- The application checks for date conflicts.
- A renter can submit a booking request.
- Renters can view their booking status.
- Owners can view bookings relevant to their products.
- Owners can accept or reject booking requests.
- Owners can mark approved rentals as handed over.
- Owners can mark handed-over rentals as returned/received.

### 4.5 Administrator area

- Basic admin dashboard.
- Manage users.
- Review reported products.
- Moderate listings.
- Admin can approve, deactivate, or remove a reported listing using the documented moderation route purpose.

### 4.6 File handling and security

- Support meaningful user-uploaded images/documents as required by the common project requirements and RentIt product images.
- Validate uploaded file type and size.
- Do not trust the original filename.
- Store upload configuration through appropriate application configuration rather than exposed secrets.
- Every state-changing POST form must include CSRF protection.
- Apply server-side validation.
- Apply ownership checks.
- Prevent users from accessing or modifying another user’s records by changing an ID in the URL.

## 5. Business rules and validations

1. Owners cannot rent their own products.
2. End date must be after start date.
3. Dates cannot be in the past.
4. A product cannot have overlapping confirmed bookings.
5. Rental price is calculated using the number of rental days and daily price.
6. Only approved bookings can proceed to handover.
7. Only the owner of a product can manage its listing and make booking decisions.
8. Protected routes must verify role and, where applicable, ownership.
9. Invalid form input must be rejected through server-side validation.
10. Booking status transitions must follow the documented workflow: request → owner decision → approved handover → returned/received, with rejection supported.

## 6. Main user workflow

### Successful path

1. Owner registers.
2. Owner lists a product with its daily rental price and pickup location.
3. Renter browses products and filters by category or locality.
4. Renter opens product details.
5. Renter selects start and end dates and submits a booking request.
6. Application calculates duration and total price and checks date conflicts.
7. Owner approves the request.
8. Owner marks the approved rental as handed over.
9. Owner later marks the rental as returned/received.
10. Renter tracks the booking status.

### Rejected/invalid paths to test

- Owner attempts to book/rent their own product.
- Start date is in the past.
- End date is not after start date.
- Requested dates overlap a confirmed booking.
- Unauthorized user accesses another user’s product or booking.
- Non-owner attempts to edit a product or make its booking decision.
- Handover is attempted before approval.
- Invalid or oversized upload is submitted.
- Missing/invalid form values are submitted.
- CSRF token is missing or invalid.
- Admin moderation is attempted by a non-admin.

## 7. Required technology stack and restrictions

| Layer/concern | Required technology or concept |
|---|---|
| Frontend | HTML5, CSS3, Jinja2 templates, template inheritance, normal browser navigation and HTML forms |
| Backend | FastAPI, routing, path parameters, query parameters, request handling, redirects |
| Database | SQLAlchemy ORM, relational models, relationships, CRUD operations, Alembic migrations |
| Authentication | Password hashing, login/logout, server-side sessions, cookies, role-based authorization |
| Security | CSRF protection for state-changing forms, ownership checks, server-side validation |
| Files | Static CSS/images, user-uploaded images/documents, file type and size validation |

The source document explicitly prohibits:

- JavaScript.
- React.
- AJAX.
- Fetch API.
- Frontend API calls.
- JWT authentication.
- Pagination.
- Payment gateways.
- Maps APIs.
- Email/SMS integrations.
- WebSockets.
- Real-time features.

All pages must be rendered by the server using Jinja2. GET routes display pages; POST routes process state-changing forms and should redirect after successful actions. Search/filter forms use GET; state-changing forms use POST.

## 8. Database requirements

The suggested main entities are:

- `User`
- `OwnerProfile` or role-specific profile fields
- `Product`
- `Booking`
- `Report`

A separate booking status/history table is optional and is not mandatory.

The database must:

- Use relational models and SQLAlchemy ORM.
- Define primary keys, foreign keys, and relationships.
- Support the documented CRUD operations and workflow queries.
- Enforce ownership and role checks at the application level.
- Use Alembic migrations for schema changes.
- Avoid unnecessary entities or fields.
- Target approximately 5–7 main entities, consistent with the common project scope.

The DOCX does not prescribe exact columns, SQL data types, relationship cardinalities beyond the described workflow, or whether role-specific profile data must be a separate table. These remain clarification items before implementation.

## 9. Required routes

The following are the documented suggested server-rendered routes. Route names may be adjusted only while preserving the required functionality.

| Method | Route | Access | Purpose |
|---|---|---|---|
| GET | `/` | Public | Home page and available products |
| GET / POST | `/register/owner` | Public | Display owner registration and create account |
| GET / POST | `/register/renter` | Public | Display renter registration and create account |
| GET / POST | `/login` | Public | Display login form and authenticate |
| POST | `/logout` | Authenticated | End the current session |
| GET | `/owner/products` | Owner | View own product listings |
| GET / POST | `/owner/products/new` | Owner | Display product form and create listing |
| GET / POST | `/owner/products/{product_id}/edit` | Product owner | Edit an owned listing |
| POST | `/owner/products/{product_id}/availability` | Product owner | Update product availability |
| GET | `/products` | Public/Renter | Browse and filter products using query parameters |
| GET | `/products/{product_id}` | Public/Renter | View product details |
| POST | `/products/{product_id}/book` | Renter | Submit a rental booking request |
| GET | `/bookings` | Owner/Renter | View relevant bookings |
| POST | `/bookings/{booking_id}/decision` | Product owner | Accept or reject a booking request |
| POST | `/bookings/{booking_id}/handover` | Product owner | Mark an approved rental as handed over |
| POST | `/bookings/{booking_id}/returned` | Product owner | Mark a rental as returned |
| GET | `/admin` | Admin | Admin dashboard |
| POST | `/admin/products/{product_id}/moderate` | Admin | Approve, deactivate, or remove a reported listing |

## 10. API requirements

The documentation describes server-rendered routes, **not JSON API endpoints**. The required interface is:

- FastAPI HTTP routes.
- HTML responses rendered with Jinja2 for GET pages.
- HTML form handling for POST actions.
- Redirects after successful state-changing actions.
- Query parameters for search and filtering.

No separate REST/JSON API is required by the DOCX.

## 11. Required pages

At minimum, the application must provide:

- Public home page.
- Login page.
- Owner registration page.
- Renter registration page.
- Role-specific dashboard or landing page.
- Profile view and profile edit page.
- Product browse/list page.
- Product detail page with owner details.
- Owner product create/edit pages.
- Owner product listing/management page.
- Booking request form/workflow pages.
- Booking views/status pages for owners and renters.
- Basic admin dashboard and management/moderation pages.

All pages must use Jinja2 templates and template inheritance.

## 12. Planning and submission requirements

Before full implementation, prepare:

- Entity Relationship Diagram showing main entities, columns, primary keys, foreign keys, and relationships.
- User-flow diagram showing the main workflow, including successful and rejected/invalid paths.
- Route list showing HTTP method, URL, allowed role, and purpose.
- Identification of pages requiring HTML forms.
- Identification of GET discovery forms and POST state-changing forms.
- Design submission for review before full implementation.

## 13. Non-functional and evaluation requirements

Documented quality/security expectations:

- Clear local setup and startup instructions.
- Passwords never stored in plain text.
- Secure session and cookie-based authentication.
- Role authorization and ownership protection.
- CSRF protection on all state-changing forms.
- Server-side input validation.
- Safe upload handling with file type and size validation.
- Backend SQLAlchemy search/filter queries.
- Alembic-managed schema changes.
- Demonstrable workflows from relevant user roles.

Evaluation weighting:

| Area | Marks |
|---|---:|
| Database design and ORM relationships | 15 |
| Authentication and session management | 15 |
| Authorization and CSRF protection | 15 |
| Jinja2 templates and frontend implementation | 15 |
| CRUD operations and business logic | 20 |
| File handling and SQLAlchemy queries | 10 |
| Project explanation and demonstration | 10 |
| **Total** | **100** |

## 14. Requirements checklist

All items below are implemented and verified by the automated suite (`python -m pytest -q`). The clarified defaults remain recorded in section 16.

### Documentation and design

- [x] Create ERD with documented entities, columns, keys, and relationships.
- [x] Create user-flow diagram with successful and rejected/invalid paths.
- [x] Create complete route list.
- [x] Mark every page form as GET discovery or POST state-changing.
- [x] Submit design for review before full implementation.

### Stack and architecture

- [x] FastAPI backend.
- [x] HTML5/CSS3 frontend.
- [x] Jinja2 templates with inheritance.
- [x] SQLAlchemy ORM and relational relationships.
- [x] Alembic migrations.
- [x] Server-side sessions and cookies.
- [x] Password hashing.
- [x] No React, AJAX, Fetch, JWT, pagination, or external integrations prohibited by the DOCX. (Project-owner-approved deviation: one optional deferred `app/static/app.js` adds UI conveniences only; all workflows work without JavaScript — see `docs/HANDBOOK_ALIGNMENT.md`.)

### Authentication and authorization

- [x] Owner registration.
- [x] Renter registration.
- [x] Login.
- [x] Logout.
- [x] Session persistence and expiry.
- [x] Owner, renter, and admin authorization.
- [x] Profile view/update.
- [x] Ownership checks on products and bookings.

### Products and discovery

- [x] Owner product create.
- [x] Product view.
- [x] Product edit.
- [x] Product availability update.
- [x] Product image upload.
- [x] Upload type validation.
- [x] Upload size validation.
- [x] Safe filename/storage handling.
- [x] Product-name search.
- [x] Category filter.
- [x] Location filter.
- [x] Owner details on product view.

### Booking workflow

- [x] Renter date selection.
- [x] Start/end date validation.
- [x] Past-date validation.
- [x] Rental duration calculation.
- [x] Total price calculation.
- [x] Confirmed-booking overlap check.
- [x] Booking request creation.
- [x] Owner accept/reject.
- [x] Approved-only handover.
- [x] Handover status update.
- [x] Returned/received status update.
- [x] Owner and renter booking views.
- [x] Owner cannot rent own product.

### Administration

- [x] Admin dashboard.
- [x] User management.
- [x] Reported-product review.
- [x] Product moderation.
- [x] Admin-only moderation authorization.

### Security and verification

- [x] CSRF protection on every state-changing form.
- [x] Server-side validation.
- [x] Invalid input/error handling.
- [x] Unauthorized ID-manipulation tests.
- [x] Role-access tests.
- [x] Booking business-rule tests.
- [x] Upload security tests.
- [x] Full workflow demonstration for owner, renter, and admin.

## 15. Clarifications identified before implementation

The DOCX does not specify the following details. I will not invent them without approval:

1. **Database engine:** SQLite, PostgreSQL, or another SQLAlchemy-supported relational database.
2. **Exact profile schema:** separate `OwnerProfile`/`RenterProfile` tables versus role-specific fields on `User`.
3. **Exact columns and data types:** especially `User`, profile, `Product`, `Booking`, and `Report`.
4. **Booking status vocabulary and allowed transitions:** exact stored values for requested, approved, rejected, handed-over, returned, and any cancellation state.
5. **Rental-day convention:** whether both selected dates are charged, or duration is calculated as the date difference (`end - start`).
6. **Product availability semantics:** exact meaning and allowed values of the availability field, and whether unavailable products can still have existing bookings.
7. **Report creation workflow:** the document requires admin review of reported products but does not specify a user-facing report route/form or report fields.
8. **Moderation action behavior:** exact meaning of approve, deactivate, and remove, including whether “remove” is soft deletion.
9. **Upload policy:** permitted image/document extensions, maximum file size, storage directory, and whether one or multiple product images are required.
10. **Session implementation details:** session library/mechanism, cookie attributes, and exact expiry duration.
11. **CSRF implementation details:** token mechanism/library and token failure response.
12. **Admin provisioning:** how the initial administrator account is created.
13. **UI styling requirements:** the DOCX requires HTML5/CSS3 but does not specify a CSS framework, visual design, or exact responsive breakpoints.
14. **Password and profile validation rules:** minimum password policy and exact required profile fields are not stated.

These were implementation decisions, not additional requirements. The defaults used for this build are recorded below.

## 16. Approved implementation defaults used for this build

The application build uses the following minimal defaults for details the DOCX leaves open:

- SQLite for local development.
- Separate `OwnerProfile` and `RenterProfile` entities.
- Rental duration is `end_date - start_date`; the end date is not charged.
- JPEG, PNG, and WebP product images up to 5 MB, stored using generated filenames.
- Signed server-side session cookie with a one-hour expiry.
- CSRF token stored in the server-side session and included in every POST form.
- Admin account seeded from `ADMIN_EMAIL` and `ADMIN_PASSWORD` environment values.
- Product reports are submitted by authenticated users so the required admin report-review feature is usable.
