# RentIt Demonstration Guide

A short end-to-end walkthrough for evaluation. Run the application first:

```powershell
alembic upgrade head
python -m scripts.seed_demo
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>.

## Demo accounts

| Role | Email | Password |
|---|---|---|
| Owner | `demo-owner@example.com` | `password123` |
| Renter | `demo-renter@example.com` | `password123` |
| Admin | `admin@example.com` | `change-this-password` |

## 1. Discovery (public / Renter)

1. Open the home page and use the search form with a product name, category, or location.
2. Open **Browse** to see the three GET filters and the full catalogue.
3. Open a product to view its image, description, owner, condition, rate, and availability.
4. Click the moon/sun button in the header (or **Theme** at the bottom of the workspace sidebar after signing in) to switch between the refined lemon-ivory light theme and the deep pine dark theme. With no saved choice, the site follows the device's light/dark setting.

Expected: results are filtered by SQLAlchemy on the server; the optional `app.js` only auto-submits changed `select` filters for convenience, and pressing Search works with JavaScript disabled. The theme choice applies to every page and survives reloads and new tabs in this browser via `localStorage`; the button shows a moon in light mode and a sun in dark mode. With JavaScript disabled the toggle stays hidden, yet pure CSS still follows the device's `prefers-color-scheme`, so the whole site remains usable in either theme.

## 2. Owner creates a listing

1. Log in as the owner.
2. Open **My products → Add product**.
3. Enter a name, category, description, daily rate, pickup location, condition, and a JPG/PNG/WebP image under 5 MB.
4. Save.

Expected: the listing appears in **My products** and on the public catalogue. Invalid file types, oversized files, negative prices, and non-daily rate units are rejected with a message, and entered values are preserved.

## 3. Renter requests a booking

1. Log in as the renter.
2. Open a product and choose a start date and end date (end date exclusive).
3. Submit the request.

Expected: the request is stored as **Pending**; rental days are `end - start`; the total is `daily rate × rental days`. Past dates, equal/reversed dates, and dates overlapping an approved booking are rejected.

## 4. Owner approves and completes the rental

1. Log in as the owner and open **Dashboard** or **Bookings**.
2. On the pending request, choose **Approve** (or **Reject**).
3. For an approved request, choose **Handover**.
4. For a handed-over request, choose **Mark returned**.

Expected status sequence:

```text
Pending → Approved → Handed Over → Returned
```

A rejected request ends the workflow. Handover is blocked before approval, and return is blocked before handover.

## 5. Availability and overlap demonstration

1. Create two pending requests for the same product with overlapping dates.
2. Approve the first request.
3. Try to approve the second.

Expected: the second approval is rejected because availability is re-checked inside a transaction.

## 6. Admin oversight

1. Log in as the admin.
2. Open **Admin**.
3. Activate or deactivate a user.
4. Approve, deactivate, or remove a listing.
5. Review any reported listings.

Expected: only admins can reach these actions; owner and renter attempts return `403`.

## 7. Built-in Help Assistant

1. On any public or workspace page, click the floating **Need help?** launcher in the bottom-right corner (it becomes a circular chat-bubble icon on mobile).
2. The assistant opens in a popup card above the button (a full-width bottom sheet on mobile). Ask a question such as **What happens if dates overlap?** and submit it with **Ask**.
3. Close the popup with **X**, `Esc`, or by clicking outside it; reopen it and your conversation is still there.
4. Open **Help** in the header or footer, or go to `/help`, for the standalone full-page version. Pick a suggested question such as **How is the total price calculated?**, or type your own question and press **Ask**.
5. Try **What happens if dates overlap?**, **How do I upload a listing photo?**, and **Can I rent my own item?**.
6. Submit an unrelated question such as `zzz unknown banana rocket`.

Expected: the floating launcher opens a popup with the **RentIt Help Assistant** header, close button, embedded chat, and Ask form; it is hidden on `/login`, `/register/*`, and `/help`. The full `/help` page shows a chat-style transcript with your question, the assistant's answer, suggested page links, and quick-question chips. Answers match RentIt's real rules (daily rate x rental days, end date exclusive, only Approved or Handed Over bookings block dates, JPG/PNG/WebP up to 5 MB, owners cannot rent their own items). Unmatched questions get a helpful fallback instead of failing. Everything is a server-rendered GET form: no external AI service, API key, network call, or JavaScript is required; with JavaScript disabled the launcher is a plain link to `/help`, and a small note on the page states how the assistant works.

## 8. Security checks worth showing

- Submit a POST form without the CSRF field → rejected.
- Change a product or booking ID in the URL while logged in as another user → `403` or redirect, never data access.
- Open `/owner/products` as a renter or `/admin` as an owner → redirected to login.
- Upload a `.txt` file or a file over 5 MB → rejected.
- Inspect the browser source → one deferred optional `app.js` with no inline scripts and no Fetch/AJAX or frontend API calls; disable JavaScript and the full workflow still works, the theme toggle is hidden, and the site still follows the system light/dark setting on every page.

## Automated evidence

```powershell
python -m pytest -q
```

Expected: **39 passed**, covering every documented route, the dedicated booking request page, persistent workspace sidebar checks, progressive-enhancement hooks (including the theme toggle markup and light/dark CSS hooks), built-in Help Assistant topics and fallback, the floating Help Assistant widget and its embed layout, all invalid paths, the complete lifecycle, overlap re-checking, CSRF failures, upload validation, ownership checks, and discovery filters.
