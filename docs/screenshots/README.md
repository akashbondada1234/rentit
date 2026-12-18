# Screenshots

A small, curated set of screenshots captured from a clean, seeded database with
the current build. They cover the main public, Renter, Owner and Admin
workflows, plus one dark-mode capture.

| File | Role | What it demonstrates |
|---|---|---|
| `home.png` | Public | Split hero, five-field "Find Items to Rent" search panel, and the available listings grid |
| `products.png` | Public/Renter | Browse Listings with the server-rendered search and filter panel |
| `product-detail-renter.png` | Renter | Product detail with photos, rate, owner, condition, booking states and the "Request a Booking" action |
| `booking-form.png` | Renter | Request a Booking page with dates, duration, estimated total, booking states and per-item history |
| `renter-bookings.png` | Renter | Renter booking history with status tabs and lifecycle badges |
| `owner-dashboard.png` | Owner | Owner workspace with stat cards, booking tabs and approve/reject/handover/return actions |
| `admin-dashboard.png` | Admin | Admin dashboard with user management, listing moderation and open reports |
| `help-widget.png` | Public | Floating **Need help?** popup with the built-in Help Assistant |
| `home-dark.png` | Public | Home page in the deep pine dark theme |

All pages are server-rendered HTML/CSS. The optional deferred `app.js` adds only
progressive-enhancement conveniences such as the live booking estimate, upload
preview, password show/hide, filter auto-submit and the remembered light/dark
theme toggle. The light lemon-ivory and dark deep-pine themes use the same CSS
custom properties; first visits follow the device's `prefers-color-scheme`, and
the header/sidebar toggle saves a manual override in `localStorage`.
