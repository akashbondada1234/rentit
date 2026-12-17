"""RentIt's built-in Help Assistant.

A small, local, dependency-free FAQ matcher. It normalises the visitor's
question, scores it against fixed RentIt help topics using keyword and phrase
matches, and returns the best answer. It never calls an external AI service,
needs no API key, and makes no network requests. The page is a plain GET form,
so it keeps working with JavaScript disabled.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class HelpTopic:
    id: str
    title: str
    phrases: tuple[str, ...]
    keywords: tuple[str, ...]
    paragraphs: tuple[str, ...]
    links: tuple[tuple[str, str], ...]


TOPICS: tuple[HelpTopic, ...] = (
    HelpTopic(
        id="overview",
        title="What RentIt is",
        phrases=(
            "what is rentit", "what does rentit do", "how does rentit work",
            "how does rentit", "about rentit", "explain rentit",
            "how does the site work", "how does this site work",
            "how does this work", "how does the platform work",
            "how does it work", "how to use rentit", "how do i use rentit",
            "what is this site", "what is this website", "rentit overview",
        ),
        keywords=("rentit", "platform", "marketplace"),
        paragraphs=(
            "RentIt is a peer-to-peer rental marketplace where people list things they own "
            "and renters request them for specific dates. Every listing belongs to a real "
            "owner, and no payment is collected on the site.",
            "Owners create and manage listings, approve or reject booking requests, hand items "
            "over, and mark them returned. Renters search listings and request bookings. Admins "
            "moderate listings and accounts and review reports.",
            "The usual flow is: request dates, get owner approval, hand over the item, then "
            "return it. Use the links below to jump in.",
        ),
        links=(("Browse listings", "/products"), ("List an item", "/register/owner"),
               ("Join as a renter", "/register/renter")),
    ),
    HelpTopic(
        id="booking-flow",
        title="How bookings work",
        phrases=(
            "how do bookings work", "how do i book", "how to book", "how do i rent",
            "how to rent", "request a booking", "request booking", "booking request",
            "make a booking", "make booking", "book an item", "book a product",
            "book something", "booking process", "start a booking", "bookings work",
            "how do bookings",
        ),
        keywords=("book", "booking", "bookings", "reserve", "reserving", "rent"),
        paragraphs=(
            "To request a rental: log in as a Renter, browse listings, open the item you want, "
            "and choose Request a Booking (the page is at /products/{id}/book).",
            "Pick a start date and an end date, then submit. The start date must be today or "
            "later and the end date must be after the start date. The listing must be active "
            "and available. The request is saved as Pending for the owner to review.",
            "The owner then approves or rejects it. If approved, the owner hands the item over "
            "and later marks it returned. Follow every request under My Bookings. Owners cannot "
            "book their own listings.",
        ),
        links=(("Browse listings", "/products"), ("My Bookings", "/bookings"),
               ("Join as a renter", "/register/renter")),
    ),
    HelpTopic(
        id="lifecycle",
        title="Booking statuses and lifecycle",
        phrases=(
            "booking statuses", "booking status", "life cycle", "lifecycle",
            "what happens after", "what happens next", "after i request", "after booking",
            "mark returned", "mark as returned", "handed over", "handover",
            "approve a booking", "approve booking", "reject booking", "reject a booking",
            "who approves", "booking states",
        ),
        keywords=("pending", "approved", "rejected", "returned", "status", "statuses",
                  "approve", "reject", "handover", "workflow"),
        paragraphs=(
            "A booking has five possible states: Pending, Approved, Rejected, Handed Over, and "
            "Returned. The normal path is Pending -> Approved -> Handed Over -> Returned; "
            "Rejected ends the request.",
            "The renter submits the request as Pending. The item's owner reviews it: Approve "
            "moves it to Approved, and Reject ends the workflow. After approval, the owner "
            "clicks Handover when the item changes hands, then Mark returned once it comes back.",
            "Handover is only allowed on Approved bookings, and Mark returned is only allowed "
            "on Handed Over bookings. Only Approved and Handed Over bookings count as confirmed "
            "when checking availability.",
        ),
        links=(("My Bookings", "/bookings"), ("Dashboard", "/dashboard")),
    ),
    HelpTopic(
        id="pricing",
        title="How pricing is calculated",
        phrases=(
            "how is the total", "how is total", "total price", "price calculated",
            "total cost", "how much does", "how much is", "how much do", "how much",
            "daily rate", "rental days", "daily price", "price work", "pricing work",
            "calculate total", "calculate price", "cost calculated", "how is price",
            "how is the price", "how is cost", "rental cost",
        ),
        keywords=("price", "pricing", "cost", "total", "rate", "fee", "fees", "calculate",
                  "calculated", "estimate", "estimated", "charged", "charge", "rupees", "inr"),
        paragraphs=(
            "The total is calculated on the server as daily rate \u00d7 rental days. Rental days are "
            "counted as end date minus start date, because the end date is exclusive.",
            "For example, at \u20b91,200 per day, a rental from 15 June to 18 June is 3 rental "
            "days (15, 16, and 17 June), so the total is \u20b93,600.",
            "The Request a Booking page shows the current estimate; with JavaScript enabled it "
            "updates live as you change the dates, and the server always recalculates the exact "
            "duration and total when you submit.",
            "RentIt does not collect payments, deposits, or fees \u2014 any payment is arranged "
            "directly between the renter and the owner.",
        ),
        links=(("Browse listings", "/products"), ("My Bookings", "/bookings")),
    ),
    HelpTopic(
        id="dates",
        title="Dates and duration rules",
        phrases=(
            "end date", "start date", "date range", "date rules", "exclusive",
            "how many days", "past date", "past dates", "same day", "date exclusive",
            "when does the rental end",
        ),
        keywords=("dates", "date", "duration", "days", "start", "end", "today",
                  "tomorrow", "exclusive"),
        paragraphs=(
            "Pick any start date from today onward. The end date must be strictly after the "
            "start date. The end date is exclusive: it is the day the item comes back and is "
            "not billed.",
            "Example: 15 June to 18 June is 3 rental days (15, 16, and 17 June). Using the same "
            "day for both dates, an earlier end date, or a start date in the past is rejected.",
            "If you change the dates on the booking form, the server confirms the exact "
            "duration and total when you submit.",
        ),
        links=(("Browse listings", "/products"), ("My Bookings", "/bookings")),
    ),
    HelpTopic(
        id="overlap",
        title="Overlapping dates and availability",
        phrases=(
            "dates overlap", "date overlap", "overlapping dates", "overlapping booking",
            "overlapping bookings", "overlap", "double book", "double booked",
            "already booked", "blocked dates", "block dates", "same dates",
            "conflicting dates", "date conflict", "unavailable dates", "what happens if",
        ),
        keywords=("overlap", "overlaps", "overlapping", "conflict", "conflicts", "blocked",
                  "confirmed", "availability"),
        paragraphs=(
            "Confirmed bookings block overlapping dates for the same item. Only bookings that "
            "are Approved or Handed Over count as confirmed \u2014 Pending, Rejected, and "
            "Returned bookings do not block dates.",
            "Overlap is checked using exclusive end dates, so a booking ending on 18 June does "
            "not conflict with another booking starting on 18 June. For example, 15\u201318 June "
            "overlaps 17\u201320 June, but not 18\u201321 June.",
            "Overlapping confirmed dates are rejected when a renter submits a request. The "
            "owner's approval also re-checks availability inside a transaction, so if two "
            "pending requests overlap, only the first one approved can succeed.",
        ),
        links=(("Browse listings", "/products"), ("My Bookings", "/bookings")),
    ),
    HelpTopic(
        id="upload",
        title="Listing photos and uploads",
        phrases=(
            "upload a photo", "upload photo", "upload a picture", "upload picture",
            "upload an image", "upload image", "listing photo", "listing image",
            "product photo", "product image", "photo upload", "image upload",
            "picture upload", "file size", "file type", "file types",
            "how do i upload", "how to upload", "add a photo", "change the photo",
            "replace the photo", "upload",
        ),
        keywords=("upload", "uploads", "photo", "photos", "image", "images", "picture",
                  "pictures", "jpg", "jpeg", "png", "webp", "file", "size", "mb"),
        paragraphs=(
            "On the owner listing form (Add Listing at /owner/products/new) the product image "
            "is required and must be a JPG, PNG, or WebP file up to 5 MB.",
            "The server checks the file type, extension, and size, then saves the image under a "
            "randomly generated filename \u2014 the original filename is not used. Files that "
            "are too large or the wrong type are rejected with a message and your entered "
            "values are kept.",
            "When editing a listing the image is optional: leave it blank to keep the current "
            "photo. With JavaScript enabled the form also shows an instant preview and an early "
            "type/size warning, but the server always validates again.",
        ),
        links=(("Add Listing", "/owner/products/new"), ("My Listings", "/owner/products")),
    ),
    HelpTopic(
        id="listing-management",
        title="Listing and managing items",
        phrases=(
            "list an item", "list a product", "list something", "add a listing",
            "add listing", "add new listing", "create a listing", "create listing",
            "new listing", "edit listing", "edit my listing", "edit a listing",
            "pause listing", "pause my listing", "deactivate listing",
            "deactivate my listing", "deactivate a listing", "remove listing",
            "remove my listing", "delete listing", "delete my listing",
            "manage listings", "manage listing", "my listings", "my listing",
            "update listing", "change listing", "change price", "edit product",
            "create product", "add product", "how do i list",
        ),
        keywords=("listing", "listings", "list", "item", "items", "product", "products",
                  "category", "condition", "pickup", "pause", "enable", "deactivate",
                  "edit", "create"),
        paragraphs=(
            "Owners manage their items under My Listings (/owner/products). Choose Add Listing "
            "to create one: name, category, description, a positive daily price (daily rate "
            "only), pickup location, condition, and a JPG/PNG/WebP photo up to 5 MB.",
            "From My Listings you can edit any field or replace the photo, Pause/Enable "
            "availability, or Deactivate a listing. Paused items stay visible but cannot be "
            "booked; deactivated items are hidden from public pages and cannot be booked.",
            "Owners can only edit or manage their own listings; other owners' records are "
            "blocked.",
        ),
        links=(("My Listings", "/owner/products"), ("Add Listing", "/owner/products/new")),
    ),
    HelpTopic(
        id="own-item",
        title="Renting your own item",
        phrases=(
            "rent my own", "rent my own item", "rent my own product", "rent my own listing",
            "rent own", "renting my own", "renting own", "own item", "own items",
            "own product", "own products", "own listing", "own listings",
            "my own item", "my own product", "my own listing", "book my own",
            "book own", "hire my own", "rent out my own",
        ),
        keywords=("own",),
        paragraphs=(
            "No \u2014 owners cannot rent their own products. Booking is a renter-only action, "
            "and the server also rejects any self-rental attempt with the message that owners "
            "cannot rent their own products.",
            "Each account has one role, so an owner who wants to rent something from someone "
            "else should register a separate Renter account with a different email address.",
        ),
        links=(("Register as a renter", "/register/renter"), ("Browse listings", "/products")),
    ),
    HelpTopic(
        id="roles",
        title="Roles and registration",
        phrases=(
            "what are the roles", "three roles", "user roles", "account types",
            "account type", "which role", "register as", "sign up as", "signup as",
            "create an account", "make an account", "who can use", "owner or renter",
            "renter account", "owner account", "register owner", "register renter",
            "how do i register", "how to register", "difference between owner and renter",
            "what can an owner do", "what can the owner do", "what does an owner do",
            "what does the owner do", "what can a renter do", "what does a renter do",
            "what can renters do", "what can owners do",
        ),
        keywords=("role", "roles", "register", "registration", "signup", "sign", "account",
                  "accounts", "renter", "owner", "permissions", "permission"),
        paragraphs=(
            "RentIt has three roles. An Owner lists items, manages availability, approves or "
            "rejects booking requests, marks handover and return, and cannot rent their own "
            "items. A Renter searches listings, requests bookings, follows their status, and "
            "can report listings. An Admin moderates listings and non-admin accounts and "
            "reviews reported items.",
            "Choose Owner or Renter when you register (/register/owner or /register/renter). "
            "Each account has a single role. Admin accounts are not created through the public "
            "site: they are created on startup from ADMIN_EMAIL and ADMIN_PASSWORD in the "
            "server's .env file.",
        ),
        links=(("Register as owner", "/register/owner"),
               ("Register as renter", "/register/renter"), ("Log in", "/login")),
    ),
    HelpTopic(
        id="login",
        title="Login, logout, and passwords",
        phrases=(
            "log in", "login", "sign in", "log out", "logout", "sign out",
            "forgot password", "forgot my password", "reset password", "change password",
            "can't log in", "cannot log in", "cant log in", "can't login", "cannot login",
            "cant login", "can't sign in", "cannot sign in", "session expire",
            "session expires", "inactive account", "account locked", "account inactive",
            "deactivated account", "password rules", "password length",
        ),
        keywords=("password", "passwords", "credentials", "session", "cookie", "cookies",
                  "deactivated"),
        paragraphs=(
            "Log in at /login with your email and password, and use Logout (in the account menu "
            "or workspace sidebar) to end your session. Sessions use a signed cookie that lasts "
            "one hour.",
            "Passwords must be at least 8 characters at registration and are stored only as "
            "Argon2id hashes. There is no self-service password reset or change-password page, "
            "and no email is sent.",
            "If your account was deactivated by an admin, login is refused until an admin "
            "reactivates it. If you forgot your password, ask the admin or project owner to "
            "reset it in the database.",
        ),
        links=(("Log in", "/login"), ("Register as owner", "/register/owner"),
               ("Register as renter", "/register/renter")),
    ),
    HelpTopic(
        id="admin",
        title="Admin moderation and oversight",
        phrases=(
            "what can the admin do", "what can an admin do", "admin dashboard",
            "admin console", "admin panel", "admin do", "moderate listing",
            "moderate listings", "moderate a listing", "approve listing",
            "deactivate a user", "deactivate user", "activate a user", "activate user",
            "deactivate an account", "deactivate account", "deactivate my account",
            "user management", "listing moderation", "admin access", "moderation",
            "admin account", "admin",
        ),
        keywords=("admin", "admins", "moderate", "moderation", "suspend", "suspended"),
        paragraphs=(
            "Admins use the Admin console at /admin. It shows marketplace stats, user "
            "management, listing moderation, and open reports.",
            "Admins can activate or deactivate non-admin users and can Approve, Deactivate, or "
            "Remove any listing. Deactivating or removing a listing hides it from public pages "
            "and blocks new bookings; deactivating a user prevents that user from logging in.",
            "Signed-in users can report a listing from its detail page, and those reports appear "
            "in the admin console. Admin accounts cannot be deactivated from the dashboard, and "
            "owner or renter attempts to reach admin actions are rejected.",
        ),
        links=(("Admin console", "/admin"), ("Log in", "/login")),
    ),
    HelpTopic(
        id="report",
        title="Reporting a listing",
        phrases=(
            "report a listing", "report listing", "report this listing", "report an item",
            "report item", "report a product", "report product", "report a user",
            "report user", "report someone", "how do i report", "how to report",
            "something wrong", "suspicious listing", "fake listing", "scam listing",
        ),
        keywords=("report", "reports", "reported", "flag", "flagged", "inappropriate",
                  "scam", "suspicious", "fake"),
        paragraphs=(
            "To report a listing, sign in with any account, open the listing's detail page, and "
            "use the Report this listing form with a short reason. The report is stored for "
            "admin review.",
            "Admins see open reports in the Admin console and can approve, deactivate, or "
            "remove the listing. There are no email notifications, so check back with an admin "
            "if the issue continues.",
        ),
        links=(("Browse listings", "/products"), ("Admin console", "/admin")),
    ),
    HelpTopic(
        id="payments",
        title="Payments and deposits",
        phrases=(
            "online payment", "payment gateway", "security deposit", "do i pay",
            "how do i pay", "how to pay", "make a payment", "make payment", "pay online",
            "pay by card", "credit card", "debit card", "cash on delivery", "upi",
            "payment", "payments", "pay",
        ),
        keywords=("pay", "payment", "payments", "paid", "deposit", "refund", "refunds",
                  "wallet", "card", "cards", "upi", "cash", "invoice", "receipt",
                  "transaction", "transactions"),
        paragraphs=(
            "RentIt does not process payments. There is no checkout, payment gateway, deposit, "
            "wallet, refund, or invoice system in the app.",
            "The booking total (daily rate \u00d7 rental days) is calculated and stored for "
            "reference only. The renter and owner arrange payment and pickup directly between "
            "themselves.",
        ),
        links=(("Browse listings", "/products"), ("My Bookings", "/bookings")),
    ),
    HelpTopic(
        id="search",
        title="Searching and filtering listings",
        phrases=(
            "find items", "find an item", "find a product", "find listings", "find something",
            "how do i search", "how to search", "search for", "search listings",
            "filter by", "browse listings", "price range", "no results", "search work",
            "filters work", "use filters", "filter listings", "search",
        ),
        keywords=("search", "filter", "filters", "filtering", "browse", "category",
                  "location", "catalogue", "catalog", "results", "sort"),
        paragraphs=(
            "Use the search panel on the home page for a quick name, category, and location "
            "search, or open Browse Listings (/products) for all filters: name keyword, "
            "category, pickup location, daily price range, and availability.",
            "Browse Listings shows available items by default; choose Any availability to "
            "include paused listings. Filters are combined and run on the server through GET "
            "query parameters, so you can bookmark or share a filtered URL.",
            "With JavaScript enabled, changing a dropdown filter submits automatically for "
            "convenience; pressing Search works with JavaScript disabled too.",
        ),
        links=(("Browse listings", "/products"), ("Home", "/")),
    ),
    HelpTopic(
        id="cancel",
        title="Cancelling or changing a booking",
        phrases=(
            "cancel a booking", "cancel booking", "cancel my booking", "cancel my request",
            "cancel request", "cancel a request", "cancellation", "change my dates",
            "change dates", "change booking", "change a booking", "edit booking",
            "modify booking", "reschedule", "rescheduling", "withdraw request",
            "withdraw booking", "update dates", "cancel",
        ),
        keywords=("cancel", "cancelled", "canceled", "cancelling", "canceling",
                  "reschedule", "rescheduling", "withdraw", "modify"),
        paragraphs=(
            "There is no self-service cancel, date-change, or reschedule button for renters or "
            "owners. A request leaves Pending only when the owner approves or rejects it.",
            "If a request is still Pending with the wrong dates, ask the owner to reject it, "
            "then submit a new request with the correct dates. For an approved rental, "
            "coordinate directly with the other person; the owner can still move it through "
            "handover and return, or an admin can review reported problems.",
        ),
        links=(("My Bookings", "/bookings"), ("Dashboard", "/dashboard")),
    ),
    HelpTopic(
        id="contact",
        title="Chat, notifications, and pickup",
        phrases=(
            "in app chat", "in-app chat", "live chat", "chat with", "chat with the owner",
            "chat with owner", "contact the owner", "contact owner", "contact a renter",
            "contact the renter", "message the owner", "message owner", "message the renter",
            "send a message", "phone number", "email address", "email notification",
            "email notifications", "text message", "sms", "whatsapp", "get notified",
            "notifications", "is it safe", "how do i stay safe", "where do i pick up",
            "where do i pick", "pickup location", "pick up the item", "pickup address",
            "delivery", "deliver", "shipping", "maps", "contact",
        ),
        keywords=("chat", "message", "messages", "messaging", "contact", "notify",
                  "notification", "notifications", "sms", "whatsapp", "delivery",
                  "deliver", "shipping", "safe", "safety"),
        paragraphs=(
            "RentIt has no in-app chat, messaging, email/SMS notifications, delivery, or maps. "
            "The listing shows the owner's name, pickup location, and condition; pickup, "
            "payment, and handover arrangements are made directly between the renter and owner.",
            "Only signed-in users can report a listing from its detail page, which sends the "
            "reason to the admin console for review. If you meet someone for a pickup, choose a "
            "safe public place and inspect the item before paying \u2014 RentIt does not process "
            "payments or verify identities.",
            "This Help Assistant is a built-in guide, not a live chat with a person; it only "
            "answers questions about using RentIt.",
        ),
        links=(("Browse listings", "/products"), ("Help", "/help")),
    ),
    HelpTopic(
        id="greeting",
        title="About the Help Assistant",
        phrases=(
            "what can you do", "what can i ask", "how can you help", "who are you",
            "what are you", "are you a bot", "are you a chatbot", "are you human",
            "are you real", "are you ai", "real person", "is this a bot",
            "how do you work", "good morning", "good afternoon", "good evening",
            "help me",
        ),
        keywords=("hi", "hello", "hey", "namaste", "greetings", "yo", "chatbot", "bot"),
        paragraphs=(
            "Hello! I am the RentIt Help Assistant \u2014 a built-in, rule-based guide. I match "
            "your question against RentIt help topics on this server, with no external AI "
            "service, API key, or network call, and I work even with JavaScript disabled.",
            "I can explain booking requests and statuses, pricing and dates, overlap rules, "
            "listing photos, owner tools, roles and login, admin moderation, reports, and what "
            "RentIt does not offer. Ask in your own words or pick a suggested question below.",
        ),
        links=(("Browse listings", "/products"), ("Help topics", "/help")),
    ),
    HelpTopic(
        id="thanks",
        title="You're welcome",
        phrases=(
            "thank you", "thanks a lot", "thanks so much", "that's all", "thats all",
            "no more questions", "goodbye", "bye bye", "see you",
        ),
        keywords=("thanks", "thank", "bye", "goodbye", "cheers"),
        paragraphs=(
            "You're welcome! Ask another RentIt question whenever you need help, or pick a "
            "suggested question below.",
        ),
        links=(("Browse listings", "/products"), ("Help", "/help")),
    ),
)

FALLBACK: HelpTopic = HelpTopic(
    id="fallback",
    title="I could not match that yet",
    phrases=(),
    keywords=(),
    paragraphs=(
        "I could not match that to one of my built-in RentIt help topics. I am a simple "
        "keyword-based guide, so rephrasing with a few plain keywords usually helps \u2014 for "
        "example 'booking status', 'total price', 'upload photo', or 'overlap dates'.",
        "I can help with bookings, dates and availability, pricing, listing photos, owner "
        "tools, roles and login, admin moderation, reports, payments, search, and "
        "cancellations. Pick a suggested question below to keep going.",
    ),
    links=(("Browse listings", "/products"), ("My Bookings", "/bookings"),
           ("Dashboard", "/dashboard")),
)

QUICK_QUESTIONS: tuple[str, ...] = (
    "How do bookings work?",
    "How is the total price calculated?",
    "What happens if dates overlap?",
    "How do I upload a listing photo?",
    "Can I rent my own item?",
    "What are the three roles?",
    "What can the admin do?",
    "Do I pay on RentIt?",
)

MAX_QUESTION_LENGTH = 200
_WORD_RE = re.compile(r"[a-z0-9']+")


def _normalise(text: str) -> str:
    text = (text or "").lower().replace("\u2019", "'").replace("\u2018", "'")
    text = re.sub(r"[^a-z0-9'\s]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _score(topic: HelpTopic, normalised: str, tokens: set[str]) -> int:
    padded = f" {normalised} "
    score = 0
    for phrase in topic.phrases:
        if f" {phrase} " in padded:
            score += 2 * len(phrase.split())
    for keyword in topic.keywords:
        if keyword in tokens:
            score += 1
    return score


def match_topic(question: str) -> HelpTopic:
    """Return the best matching topic, or FALLBACK when nothing matches."""
    normalised = _normalise(question)
    tokens = set(_WORD_RE.findall(normalised))
    best = FALLBACK
    best_score = 0
    for topic in TOPICS:
        score = _score(topic, normalised, tokens)
        if score > best_score:
            best = topic
            best_score = score
    return best


def _reply(topic: HelpTopic, question: str, matched: bool) -> dict:
    return {
        "question": question,
        "topic": topic.id,
        "title": topic.title,
        "paragraphs": list(topic.paragraphs),
        "links": [{"label": label, "href": href} for label, href in topic.links],
        "matched": matched,
    }


def answer_question(question: str) -> dict | None:
    """Answer a free-text RentIt question using only the local help topics."""
    cleaned = " ".join((question or "").split())[:MAX_QUESTION_LENGTH]
    if not cleaned:
        return None
    topic = match_topic(cleaned)
    return _reply(topic, cleaned, matched=topic is not FALLBACK)
