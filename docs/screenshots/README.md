# Screenshots

Captured from a clean, seeded database with the current application build ("Atelier" design system: refined lemon-ivory canvas (#f3f4dc) on every page, ivory cards, deep forest chrome, lime accents kept to buttons, tags and active states, Instrument Serif display type with Inter UI — no orange or navy — plus a matching deep pine dark theme (#0e1d17) shown in the Dark mode section below).

## Desktop (1347 px viewport)

| File | Role | What it demonstrates |
|---|---|---|
| `home.png` | Public | Split hero (headline + List an Item / Browse Listings on the left, four-photo product collage on the right), boxed "Find Items to Rent" search panel with five fields and Search, "Available Listings" heading with "Showing 12 items", and a five-column card grid with category pill, serif title, description, price line, pin location and "View Details →" |
| `products.png` | Public/Renter | Browse Listings header, same boxed five-field search panel, and the five-column listing grid |
| `product-detail.png` | Public | Immersive product page: large editorial photo, serif title, pickup/owner/condition meta, sticky booking rail, lifecycle states card |
| `product-detail-renter.png` | Renter | Signed-in detail page with "Request a Booking" call to action, booking states, and "Your Bookings for this Item" history |
| `register-owner.png` | Public | Split ivory/forest editorial auth panel with CSRF-protected registration form |
| `owner-dashboard.png` | Owner | Fixed forest workspace sidebar (Dashboard, My Listings, Bookings, Add Listing, My Profile, Settings, Logout), header with Add New Listing, four stat cards (Active Listings, Booking Requests, Ongoing Rentals, Completed Rentals), underlined status tabs with counts in parentheses, and the Booking Requests & Rentals table with thumbnails and Approve/Reject/Handover/Return/View Details actions |
| `owner-products.png` | Owner | Persistent workspace sidebar (My Listings active) with listing management grid and edit, pause/enable, and deactivate actions |
| `owner-bookings.png` | Owner | Persistent workspace sidebar (Bookings active) with the booking ledger, underlined status tabs with counts, formatted dates, Return/View Details actions |
| `renter-dashboard.png` | Renter | Renter workspace variant: persistent sidebar with Browse Listings, stat cards, section tabs, and recent bookings table |
| `renter-bookings.png` | Renter | Renter booking history inside the persistent workspace sidebar with underlined status tabs |
| `booking-form.png` | Renter | Dedicated "Request a Booking" page: product summary card with Category / Location / Owner and a boxed Rental Rate, Booking Details card with Start/End Date, computed Duration (3 days) + Estimated Total (₹3,600 · ₹1,200 × 3 days) in the green band and centered Submit Booking Request button, plus a rail with Booking States (Pending → Approved → Handed Over → Returned) and "Your Bookings for this Item" across all five statuses |
| `admin-dashboard.png` | Admin | Control-room dashboard: stat cards, user management, listing moderation, and report review |
| `help-assistant.png` | Public | Built-in Help Assistant: welcome message, Ask form with local-guide note, quick-question chips, shortcut cards, and the active Help nav link |
| `help-assistant-answer.png` | Public | Help Assistant conversation: an overlap question, the multi-paragraph answer with Browse listings / My Bookings links, active suggested chip, and the reflected input value |
| `help-widget.png` | Public | Floating **Need help?** launcher opened: a popup card over the dimmed home page with the RentIt Help Assistant header, close button, an answered overlap question, Ask form, and quick-question chips loaded from `/help?embed=1` |
| `workspace-menu.png` | Owner | Header links (Home, Browse Listings, My Bookings, My Listings, Help) with the RentIt logo opening the workspace menu: Dashboard, Listings, Bookings, Add Listing, My Profile, Settings, Help Assistant, Logout |
| `account-menu.png` | Owner | Account chip dropdown with My Profile, Settings, Help Assistant, and Logout |

## Mobile (390 px viewport)

| File | Role | What it demonstrates |
|---|---|---|
| `mobile-home.png` | Public | Stacked hero with collage, single-column search card, and two-column listing grid |
| `mobile-products.png` | Public | Browse Listings header, stacked search card, and two-column listing grid |
| `mobile-detail.png` | Public | Full-width product photo, stacked detail meta cards, and booking panel below the editorial copy |
| `mobile-detail-renter.png` | Renter | Signed-in detail page with Request a Booking CTA, states card, and per-item history |
| `mobile-register.png` | Public | Auth visual stacked above the registration form |
| `mobile-booking.png` | Renter | Stacked Request a Booking page: summary card, rental rate row, Booking Details form, states card, and per-item history |
| `mobile-bookings.png` | Renter | Wrapped status tabs and stacked booking cards with labeled fields |
| `mobile-renter-dashboard.png` | Renter | Compact workspace header, two-column stat cards, and stacked booking cards |
| `mobile-owner-dashboard.png` | Owner | Horizontal forest workspace bar, two-column stat cards, wrapped tabs, and booking cards with row actions |
| `mobile-owner-bookings.png` | Owner | Booking ledger on mobile with the horizontal workspace sidebar bar, tabs, and labeled action cards |
| `mobile-help.png` | Public | Stacked mobile Help Assistant: chat transcript, Ask form, wrapped suggestion chips, and single-column shortcut cards |
| `mobile-help-widget.png` | Public | Mobile popup as a full-width bottom sheet: circular chat-bubble launcher behind the dimmed backdrop, RentIt Help Assistant header with close button, answered upload-photo question, Ask form, and wrapped quick-question chips |

## Dark mode (deep pine canvas, 1347 px desktop / 390 px mobile)

Captured with the device set to dark and no saved manual choice, so each page follows the system `prefers-color-scheme` automatically. The header moon/sun button (and **Theme** at the bottom of the workspace sidebar) lets a visitor override and remember the choice; `app.js` loads the floating Help Assistant popup only for `help-widget-dark.png`.

| File | Role | What it demonstrates |
|---|---|---|
| `home-dark.png` | Public | Home page on the deep pine canvas: dark navigation with lime brand mark, hero collage, search panel, and card grid with ivory type and lime accents |
| `products-dark.png` | Public | Browse Listings with the dark search panel, category chips, and card grid |
| `product-detail-dark.png` | Public | Editorial product detail with dark booking rail and Booking States card |
| `register-owner-dark.png` | Public | Split registration panel with dark form and forest color-graded visual |
| `owner-dashboard-dark.png` | Owner | Dark workspace: pine sidebar with the **Theme** switch, stat cards, status tabs, and booking table |
| `booking-form-dark.png` | Renter | Request a Booking in dark: summary card, Booking Details form, estimate band, and per-item history |
| `admin-dashboard-dark.png` | Admin | Admin dashboard with dark moderation tables and danger-outline actions |
| `help-widget-dark.png` | Public | Floating **Need help?** popup over the dimmed dark home page with an answered overlap question |
| `mobile-home-dark.png` | Public | 390 px mobile home in dark with stacked search, two-column cards, and circular chat launcher |

All pages are server-rendered HTML/CSS. A single optional deferred `app.js` adds progressive-enhancement conveniences only (booking-estimate preview, upload preview, password show/hide, filter auto-submit, menu close, a remembered light/dark theme toggle, and opening the floating Help Assistant popup with `/help?embed=1`); all pages and workflows, including the Help Assistant launcher as a plain `/help` link, work with JavaScript disabled. The light refined lemon-ivory theme and the deep pine dark theme come from the same CSS custom properties. First visits follow the device's `prefers-color-scheme` from pure CSS, so dark mode still works with JavaScript disabled (the toggle stays hidden); with JavaScript enabled, the header/sidebar toggle saves a manual override in this browser.
