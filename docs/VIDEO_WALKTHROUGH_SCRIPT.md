# RentIt — Video Walkthrough Script

A recording-ready script for a **7–8 minute** walkthrough of RentIt. It covers the
full rental workflow (discovery → registration → booking → owner approval,
handover and return → admin), the overlap re-check, the Help Assistant, dark
mode, tests and the GitHub repository.

The narration is written to be spoken naturally — you do not need to read it
word for word. Timecodes are approximate; let the clicks breathe.

## Before you record (not part of the video)

### 1. Start from clean demo data

Stop any running server, then run this from the project folder. Deleting the
local SQLite file is optional and only resets the demo data.

```powershell
cd "C:\Users\Akash\OneDrive\Documents\Default Project\rentit"
# Activate your virtual environment first if you created one:
# .\.venv\Scripts\Activate.ps1
Remove-Item .\rentit.db -ErrorAction SilentlyContinue
alembic upgrade head
python -m scripts.seed_demo
python -m uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>. A clean seed creates **12 listings**, **10 demo
bookings**, the demo Owner and Renter, and the Admin account on startup.
Re-run the reset before the final take if you rehearsed the flow, because
`priya.demo@example.com` and the PlayStation bookings are created live.

### 2. Prepare the screen

- Record one browser window at **1920×1080** or **1366×768**, browser zoom **100%**.
- Keep these tabs ready: the app (`http://127.0.0.1:8000`), the GitHub repo
  (`https://github.com/akashbondada1234/rentit`) and a terminal in the project
  folder with the virtual environment activated.
- Turn on Do Not Disturb and close personal tabs/bookmarks.
- If you want the intro in light mode, start with the OS/browser in light
  appearance, or click the moon/sun toggle to light before recording. To clear
  a saved override, run `localStorage.removeItem('rentit-theme')` in the
  browser console and reload.
- Keep an internet connection if you want the Google Fonts to load; the site
  still works offline with fallback fonts.

### 3. Details cheat sheet

| Item | Value |
|---|---|
| App URL | `http://127.0.0.1:8000` |
| New Renter you register | `priya.demo@example.com` / `password123` |
| Seeded Renter (backup) | `demo-renter@example.com` / `password123` |
| Owner | `demo-owner@example.com` / `password123` |
| Admin | `admin@example.com` / `change-this-password` (or your `.env` values) |
| Demo product | **PlayStation 5 + GTA V Bundle** — ₹800/day, Bengaluru (no seeded bookings) |
| Booking A dates | Start = today + 3 days, End = today + 6 days → 3 days, ₹2,400 |
| Booking B dates | Start = today + 5 days, End = today + 8 days → 3 days, ₹2,400 (overlaps A) |
| Repo URL | `https://github.com/akashbondada1234/rentit` |

> **Status label note:** the table badges show **Ongoing** for `handed_over` and
> **Completed** for `returned`. The booking detail page and Help Assistant call
> the full lifecycle Pending → Approved → Handed Over → Returned.

---

## Scene 1 · Cold open & home · 0:00–0:35

**Do:** Start on the top of the home page with the hero visible. Scroll slowly
down past the "Find Items to Rent" panel and the listing cards, then back to
the top.

**Say:**
> Hi everyone, I'm Akash, and this is RentIt — a full-stack, peer-to-peer rental
> marketplace for everyday items and equipment. It's built with FastAPI and
> Jinja2 on the server, SQLAlchemy and Alembic for the database, and plain HTML
> and CSS in the browser. Over the next few minutes I'll walk through one
> complete rental — from discovery and booking, to owner approval, handover,
> return, and admin oversight — using the three roles: Owner, Renter, and Admin.

---

## Scene 2 · Discovery with GET filters · 0:35–1:25

**Do:**
1. In **Find Items to Rent**, type `camera` in **Search** and click **Search**.
   One result appears: **Canon EOS 6D Mark II Camera Kit**.
2. Clear the Search field and click **Search** again to return to all listings.
3. On the listings page, click the **Photography** category chip. Two results
   appear: the Canon camera and the DJI Mavic 3 Pro Drone. (You can also show
   the Category dropdown.)
4. Click **View Details** on the Canon camera. Scroll slowly through the photo,
   description, rate, pickup location, owner, condition and the **Booking
   States** card.

**Say:**
> Discovery is entirely server-rendered. This search box is a normal GET form:
> FastAPI reads the query parameters, SQLAlchemy filters the products, and
> Jinja renders the results. There's no JSON API and no front-end framework.
> Category chips and the other filters work the same way. Opening a listing
> shows the photos, daily rate, pickup location, owner, condition, and the
> lifecycle every booking follows: Pending, Approved, Handed over, and
> Returned. Pricing and availability rules are enforced on the server, not in
> the browser.

---

## Scene 3 · Register and log in as a Renter · 1:25–2:15

**Do:**
1. Click **Log in** in the header, then **Register as a renter** below the form.
2. Fill in:
   - Full name: `Priya Demo`
   - Email: `priya.demo@example.com`
   - Password: `password123`
   - Phone: `98765 43210`
   - Location: `Hyderabad`
3. Click **Create renter account**. You land on the login page.
4. Log in with `priya.demo@example.com` / `password123`. The home page now shows
   **Priya Demo** in the header.

**Say:**
> First, a new user registers as a renter. Passwords are hashed with Argon2,
> never stored in plain text. Every state-changing form carries a hidden CSRF
> token tied to the signed session cookie. Registration redirects to login, and
> once I sign in, RentIt stores my user ID and role in a signed, server-side
> session cookie. Owner registration works the same way, and every route checks
> both authentication and role on the server.

---

## Scene 4 · Renter requests two overlapping bookings · 2:15–3:35

**Do:**
1. Click **Browse Listings** in the header. Type `PlayStation` in **Search** and
   click **Search**. One result appears: **PlayStation 5 + GTA V Bundle**,
   ₹800/day, Bengaluru.
2. Click **View Details** on that listing, then click **Request a Booking**.
3. Set **Start Date** to today + 3 days and **End Date** to today + 6 days. The
   band updates to **3 days** and **₹2,400** (₹800 × 3 days).
4. Click **Submit Booking Request**. On **My Bookings**, the new request is at
   the top: PlayStation 5 + GTA V Bundle, 3 days, ₹2,400, **Pending**.
5. Click **Browse Listings** in the left workspace sidebar, search `PlayStation`
   again, open **View Details** → **Request a Booking**.
6. Set **Start Date** to today + 5 days and **End Date** to today + 8 days
   (3 days, ₹2,400). Click **Submit Booking Request**.
7. **My Bookings** now shows two Pending rows for the PlayStation at the top
   (newest first).

**Say:**
> Now I'll rent the PlayStation 5 bundle at ₹800 a day. I'll pick dates from
> three days from today through three days later. The end date is exclusive, so
> that's three rental days, and the preview shows ₹2,400. When I submit, the
> server recalculates the days and total and creates a Pending request — no
> payment is collected on RentIt. I'll also create a second request for
> overlapping dates. Both stay Pending because only Approved or Handed Over
> bookings count as confirmed. That sets up the approval-time check.

---

## Scene 5 · Owner approves, overlap is blocked, handover and return · 3:35–4:55

**Do:**
1. Open the account menu at the top right (**Priya Demo**) → **Logout**.
2. Click **Log in** and sign in as the Owner:
   `demo-owner@example.com` / `password123`.
3. Click the **RentIt** logo at top-left to open the workspace menu → click
   **Dashboard**. Pause on the stat cards and the **Theme** control at the bottom
   of the sidebar.
4. In **Booking Requests & Rentals**, the top two rows are both **PlayStation 5
   + GTA V Bundle** from **Priya Demo**. The **second row** is the earlier
   request; the **top row** is the overlapping second request.
5. Click **Approve** on the **second row** (the earlier request). The page moves
   to **My Bookings**: the top PS5 row is still **Pending** (the second request),
   and the second PS5 row is now **Approved**.
6. Click **Approve** on the **top row** (the overlapping second request). A notice
   appears: **"The dates now overlap another confirmed booking."** Hold for a few
   seconds so viewers can read it. The request stays **Pending**.
7. Click **Reject** on that same overlapping row. It becomes **Rejected**.
8. On the first request row (now **Approved**), click **Handover**. Its badge
   changes to **Ongoing**. Then click **Return** on that row. Its badge changes
   to **Completed**.

**Say:**
> Now I'll switch to the Owner account and open the dashboard from the workspace
> menu. The two new PlayStation requests are at the top because the table is
> newest-first. I'll approve the first request. When I try to approve the
> second, overlapping request, RentIt re-checks availability inside the database
> transaction and blocks it, because a confirmed booking now holds those dates.
> That's the overlap protection in action — not just a hint on the page. I'll
> reject the blocked request, then hand over the first rental, which the
> dashboard shows as Ongoing, and mark it returned, which shows as Completed.
> Handover only works after approval, and return only works after handover —
> the server rejects any skipped step.

---

## Scene 6 · Admin moderation · 4:55–5:45

**Do:**
1. Open the account menu (**Demo Owner**) → **Logout**. Log in as Admin:
   `admin@example.com` / `change-this-password` (or your `.env` values).
2. Click **Admin** in the header (or **Admin Console** on the home hero) to open
   the Admin Dashboard.
3. Pause on the stat cards, the **Users** table, the **Products & Moderation**
   table and the **Open Reports** panel.
4. In **Users**, find the **Priya Demo** row. Click **Deactivate** — the status
   changes to **Inactive** and the button becomes **Activate**. Click **Activate**
   to restore her to **Active**.
5. Briefly point to the product moderation actions (Deactivate, Remove, and
   Approve for inactive listings).

**Say:**
> Next, the Admin role. The admin console shows user accounts, every listing,
> and any open reports. An admin can activate or deactivate non-admin users and
> approve, deactivate, or remove listings. Admin accounts can't be deactivated
> from this dashboard. I'll deactivate Priya's account — she's immediately
> marked Inactive and the button flips to Activate — then restore it. All of
> this is authorized on the server, so an owner or renter trying to open the
> admin routes is sent away.

---

## Scene 7 · Built-in Help Assistant · 5:45–6:25

**Do:**
1. Click the floating **Need help?** launcher at the bottom-right. The **RentIt
   Help Assistant** popup opens.
2. Inside the popup, click the suggested question **What happens if dates
   overlap?** and pause on the answer and page links.
3. Close the popup with **X** (or `Esc`).
4. Click **Help** in the header to open the full **/help** page. Click the
   suggested question **How is the total price calculated?** and pause on the
   answer.

**Say:**
> RentIt also includes a built-in Help Assistant. The floating Need help button
> opens a popup on any public or workspace page. I'll ask, "What happens if
> dates overlap?" It matches my question against fixed help topics on this
> server and returns the relevant answer with useful links. The same assistant
> has a full-page view at /help. It's a normal GET form with no external AI
> service, no API key, and no outbound network calls — so it also works with
> JavaScript disabled.

---

## Scene 8 · Dark mode and progressive enhancement · 6:25–7:10

**Do:**
1. On the Help page, click the **moon** toggle at the top right. The page
   switches to the deep pine dark theme.
2. Click **Home** in the header. Scroll a little through the dark home page and
   listing cards. (Optional: open **Browse Listings** to show dark cards, then
   return Home.)
3. Leave the site in dark mode for the closing shots, or click the **sun** if
   you prefer to end in light mode.

**Say:**
> One more detail: theming. The site ships with a refined lemon-ivory light
> theme and a deep pine dark theme using the same palette on every page. On a
> first visit, CSS follows the device's system setting. The moon button in the
> header flips the theme and remembers the choice in local storage — the same
> Theme control sits in the workspace sidebar. If JavaScript is off, the toggle
> is simply hidden and the pages still follow the system theme. Everything else
> is a normal server-rendered form; app.js is optional polish like the live
> price preview and this theme toggle.

---

## Scene 9 · Tests, GitHub repository and close · 7:10–7:50

**Do:**
1. Switch to the terminal and run:
   ```powershell
   python -m pytest -q
   ```
   Show the final line: **`39 passed`**. (In editing, you can speed up or jump-cut
   the 30-second wait.)
2. Switch to the GitHub tab: `https://github.com/akashbondada1234/rentit`.
   Briefly show the README, the repo files and (optional) the screenshots/docs
   section.
3. End on the GitHub README or the dark home page.

**Say:**
> Finally, the project is backed by an automated test suite: 39 tests covering
> every route, the full booking lifecycle, CSRF, upload validation, ownership
> checks, and the Help Assistant — all passing. The complete source, migrations,
> screenshots, architecture notes and setup steps are in the public GitHub
> repository. So that's RentIt: server-rendered, role-based, and complete from
> discovery to return. Thanks for watching — the code and setup steps are linked
> below.

---

## Short cut (under 5 minutes)

If you need a tighter video, keep the same structure and skip these parts:

| Scene | Skip | Keep |
|---|---|---|
| 2 · Discovery | Camera search; go straight to **Browse Listings** → Photography | Show the server-rendered filters and one product detail |
| 3 · Register | Skip registration; log in as `demo-renter@example.com` / `password123` | Mention Owner/Renter registration and Argon2 + CSRF briefly |
| 4 · Renter | Skip the second overlapping request | One booking → preview → Pending |
| 5 · Owner | Skip the overlap attempt and reject | Approve → Handover → Return |
| 6 · Admin | Skip deactivating/restoring Priya | Show the Admin dashboard and roles |
| 7 · Help | Popup question only | Mention `/help` and local matching |
| 9 · Tests | Skip the live pytest wait; show a pre-recorded result or cut straight to GitHub | Mention 39 passing tests |

## Common slip-ups

- **Approve the correct row.** On the Owner Dashboard, approve the **second** of
  the two PlayStation rows (the earlier request). After the redirect, try to
  approve the **top** row (the second, overlapping request) to trigger the notice.
- **Use overlapping dates.** Booking A: today + 3 → today + 6. Booking B:
  today + 5 → today + 8. Both are 3 rental days; they overlap on days +5 to +6.
- **Reset before the final take.** Otherwise `priya.demo@example.com` already
  exists or the PlayStation dates are already in use.
- **Status names:** the booking page says "Handed Over" and "Returned"; the
  table badges show **Ongoing** and **Completed**.
- **Admin password:** use `change-this-password` only if `.env` still has the
  default `ADMIN_PASSWORD`; otherwise use your configured value.
