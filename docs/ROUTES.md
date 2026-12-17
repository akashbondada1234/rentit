# RentIt HTTP Route List

| Method | Route | Role | Purpose |
|---|---|---|---|
| GET | `/` | Public | Home and available products |
| GET/POST | `/register/owner` | Public | Owner registration |
| GET/POST | `/register/renter` | Public | Renter registration |
| GET/POST | `/login` | Public | Login |
| POST | `/logout` | Authenticated | Logout |
| GET | `/dashboard` | Authenticated | Role-specific owner or renter dashboard (admin redirects to `/admin`) |
| GET | `/profile` | Authenticated | View own profile |
| GET/POST | `/profile/edit` | Authenticated | Edit own profile |
| GET | `/owner/products` | Owner | Own products |
| GET/POST | `/owner/products/new` | Owner | Create product |
| GET/POST | `/owner/products/{product_id}/edit` | Product owner | Edit product |
| POST | `/owner/products/{product_id}/availability` | Product owner | Update availability |
| POST | `/owner/products/{product_id}/deactivate` | Product owner | Deactivate owned listing |
| GET | `/help` | Public | Built-in Help Assistant page (`?q=` free-text question answered by local keyword matching; `?embed=1` renders the chrome-free chat layout used inside the floating widget's popup iframe) |
| GET | `/products` | Public/Renter | Search and filter products |
| GET | `/products/{product_id}` | Public/Renter | Product and owner details |
| POST | `/products/{product_id}/book` | Renter | Create booking request |
| GET | `/bookings` | Owner/Renter | Relevant bookings |
| POST | `/bookings/{booking_id}/decision` | Product owner | Accept/reject |
| POST | `/bookings/{booking_id}/handover` | Product owner | Mark handover |
| POST | `/bookings/{booking_id}/returned` | Product owner | Mark returned |
| GET | `/admin` | Admin | User/listing dashboard |
| POST | `/admin/products/{product_id}/moderate` | Admin | Moderate listing |
| POST | `/admin/users/{user_id}/toggle` | Admin | Activate/deactivate user |
| POST | `/products/{product_id}/report` | Authenticated | Report listing for moderation |

All GET discovery filters use query parameters. All state-changing POST forms use CSRF tokens.
