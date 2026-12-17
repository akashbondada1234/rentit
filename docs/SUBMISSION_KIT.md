# RentIt — LinkedIn Post & Submission Links

Copy-paste kit for publishing the walkthrough on LinkedIn and submitting the
links in the institution's form.

## 1. GitHub repository

| Field | Value |
|---|---|
| Repository | <https://github.com/akashbondada1234/rentit> |
| Visibility | Public |
| Default branch | `main` |
| Clone URL (HTTPS) | `https://github.com/akashbondada1234/rentit.git` |

## 2. Publish on LinkedIn

1. Upload the recorded walkthrough as a **native video** on LinkedIn (MP4,
   1080p if possible). Use the main caption below.
2. Set visibility to **Public** (or "Anyone") so evaluators can open the link.
3. After publishing, open the three-dot menu on the post → **Copy link to post**.
   It looks like `https://www.linkedin.com/posts/akashbondada-...`.
4. Open that URL in a private/incognito window to confirm it loads while logged
   out. Paste that URL into the form wherever it asks for the LinkedIn post or
   video walkthrough link.

### Main LinkedIn caption (copy-paste)

```text
I just wrapped up RentIt — a full-stack peer-to-peer rental marketplace where people can list the gear they own and rent what they need. 🎥 Watch the walkthrough above.

What RentIt does:
• Three roles — Owner, Renter and Admin — with server-side authorization
• Complete booking lifecycle: Pending → Approved → Handed Over → Returned, plus rejection
• Overlap protection, including a re-check at approval time so two confirmed bookings can never clash
• Discovery with server-rendered search, category, location, price and availability filters
• Owner listings with validated image uploads, availability controls and a booking workspace
• Admin dashboard for user and listing moderation
• Built-in Help Assistant using local keyword matching (no external AI service)
• System-aware light and dark themes using the same palette on every page

Under the hood:
FastAPI · Jinja2 templates · SQLAlchemy ORM · Alembic migrations · SQLite · Argon2 password hashing · signed session cookies · CSRF protection on every state-changing form.

No React, no JSON APIs, no JWT — every page is rendered on the server, with one small optional app.js for conveniences like the live price preview and theme toggle.

The project includes setup docs, ERD and architecture diagrams, screenshots in both themes, and 39 passing pytest tests covering the full lifecycle and invalid paths.

Code + README: https://github.com/akashbondada1234/rentit

Would love your feedback — especially on the booking workflow and UX.

#FastAPI #Python #FullStackDevelopment #Jinja2 #SQLAlchemy #WebDevelopment #ProjectShowcase #RentIt
```

### Short alternate caption

```text
Finished building RentIt — a server-rendered rental marketplace with FastAPI, Jinja2, SQLAlchemy and Alembic. 🎥 Walkthrough above.

Owners list items, renters request dates, and owners approve, hand over and close each rental. The app covers three roles (Owner, Renter, Admin), overlap protection with an approval-time re-check, CSRF-protected forms, Argon2 passwords, signed session cookies, image-upload validation, a local Help Assistant, and light/dark themes.

39 pytest tests passing. No React, no JSON APIs, no JWT.

Code + README: https://github.com/akashbondada1234/rentit

#FastAPI #Python #FullStackDevelopment #Jinja2 #SQLAlchemy #WebDevelopment #RentIt
```

## 3. Submission form — copy-paste link block

Fill these in the form. Replace the two bracketed fields after posting on
LinkedIn and verifying the links.

```text
Project name: RentIt — Product Rental Marketplace
GitHub repository: https://github.com/akashbondada1234/rentit
GitHub branch: main (public repository)
Video walkthrough / LinkedIn post: [paste your LinkedIn post URL here]
LinkedIn post URL: [same LinkedIn post URL]
Live URL: Not publicly deployed — runs locally per README at http://127.0.0.1:8000
Tech stack: FastAPI, Jinja2, SQLAlchemy, Alembic, SQLite, HTML/CSS, Argon2, signed session cookies, CSRF protection
Tests: python -m pytest -q → 39 passed
Demo accounts:
  Owner: demo-owner@example.com / password123
  Renter: demo-renter@example.com / password123
  Admin: admin@example.com / change-this-password (or configured .env values)
```

### Field-by-field notes

| Possible form field | What to enter |
|---|---|
| GitHub / repository URL | `https://github.com/akashbondada1234/rentit` |
| LinkedIn post URL | The post link copied after publishing the video |
| Video demo link | The same LinkedIn post URL (or an unlisted YouTube/Drive link if the form demands a direct video URL) |
| Live / deployed URL | Leave blank if optional. The brief only requires local setup with clear instructions. If a URL is mandatory and a local address is not accepted, use the GitHub URL or note "local run only" as the form allows. |
| Project description | Use the short LinkedIn caption or the block above |
| Video file upload | Upload your recorded `.mp4` if the form has a file field |

## 4. Final checklist

- [ ] GitHub repository opens in a logged-out window and shows the README.
- [ ] Video is uploaded to the LinkedIn post and plays without being cut off.
- [ ] LinkedIn post visibility is Public and the post URL opens logged out.
- [ ] GitHub repository link is visible in the post (body or first comment).
- [ ] Video has no personal/sensitive information in tabs, notifications or the taskbar.
- [ ] Form fields pasted and submitted; take a screenshot of the confirmation.
- [ ] Local app still starts from a clean database using the README steps
      (`alembic upgrade head` → `python -m scripts.seed_demo` → run server).
