# Screenshots

Required workflow screenshots captured from a clean, seeded database with the
current build.

| File | Role | What it demonstrates |
|---|---|---|
| `home.png` | Public | Split hero, five-field "Find Items to Rent" search panel, and the available listings grid (discovery) |
| `products.png` | Public/Renter | Browse Listings with the server-rendered search and filter panel (discovery) |
| `product-detail-renter.png` | Renter | Product detail with photos, rate, owner, condition, booking states and the "Request a Booking" action (listing details) |
| `booking-form.png` | Renter | Request a Booking page with dates, duration, estimated total, booking states and per-item history (booking request) |
| `renter-bookings.png` | Renter | Renter booking history with status tabs and lifecycle badges (booking review) |
| `owner-dashboard.png` | Owner | Owner workspace with stat cards, booking tabs and approve/reject/handover/return actions (owner dashboard and booking review) |
| `admin-dashboard.png` | Admin | Admin dashboard with user management, listing moderation and open reports (admin pages) |

All pages are server-rendered HTML/CSS and Jinja2 templates. State-changing
forms use CSRF-protected POST requests, and the optional `app.js` provides only
progressive-enhancement conveniences.
