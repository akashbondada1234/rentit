import secrets
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload
from starlette.middleware.sessions import SessionMiddleware

from .assistant import QUICK_QUESTIONS, answer_question
from .config import (ALLOWED_IMAGE_EXTENSIONS, ALLOWED_IMAGE_TYPES, ADMIN_EMAIL,
                     ADMIN_PASSWORD, MAX_UPLOAD_BYTES, SESSION_HTTPS_ONLY,
                     SESSION_SECRET, UPLOAD_DIR)
from .database import Base, SessionLocal, engine, get_db
from .models import Booking, OwnerProfile, Product, Report, RenterProfile, User
from .security import csrf_token, hash_password, valid_csrf, verify_password

app = FastAPI(title="RentIt")
app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET, max_age=3600, same_site="lax", https_only=SESSION_HTTPS_ONLY)
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
templates.env.filters["status_label"] = lambda value: {
    "pending": "Pending",
    "approved": "Approved",
    "handed_over": "Ongoing",
    "returned": "Completed",
    "rejected": "Rejected",
}.get(value, value.replace("_", " ").title())
templates.env.filters["date_label"] = lambda value: f"{value.day} {value.strftime('%b %Y')}"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


@app.on_event("startup")
def startup():
    db = SessionLocal()
    try:
        if ADMIN_EMAIL and not db.scalar(select(User).where(User.email == ADMIN_EMAIL)):
            db.add(User(email=ADMIN_EMAIL, password_hash=hash_password(ADMIN_PASSWORD), role="admin",
                        full_name="Administrator"))
            db.commit()
    finally:
        db.close()


def session_identity(request: Request):
    uid = request.session.get("user_id")
    if not uid:
        return None
    return {
        "id": uid,
        "full_name": request.session.get("full_name", "Member"),
        "email": request.session.get("email", ""),
        "role": request.session.get("role", ""),
    }


def context(request: Request, **values):
    values.update({"request": request, "current_user": session_identity(request),
                   "csrf": csrf_token(request),
                   "form_values": request.session.pop("form_values", {})})
    return values


def current_user(request: Request):
    return request.session.get("user_id")


def user_from_session(request: Request, db: Session):
    uid = current_user(request)
    return db.get(User, uid) if uid else None


def require_user(request: Request, db: Session, role: str | None = None):
    user = user_from_session(request, db)
    if not user or not user.is_active or (role and user.role != role):
        return None
    return user


def redirect(path: str):
    return RedirectResponse(path, status_code=303)


def fail(request: Request, path: str, message: str, values: dict | None = None):
    request.session["flash"] = message
    if values is not None:
        request.session["form_values"] = values
    return redirect(path)


def flash(request: Request):
    return request.session.pop("flash", None)


def render(request: Request, name: str, **values):
    values["flash"] = flash(request)
    return templates.TemplateResponse(name, context(request, **values))


@app.exception_handler(404)
async def not_found_page(request: Request, exc):
    return templates.TemplateResponse("errors/404.html", context(request, flash=None), status_code=404)


def post_ok(request: Request, token: str | None):
    return valid_csrf(request, token)


def parse_dates(start: str, end: str):
    try:
        s, e = date.fromisoformat(start), date.fromisoformat(end)
    except ValueError:
        return None
    if s < date.today() or e <= s:
        return None
    return s, e


def overlap_exists(db: Session, product_id: int, start: date, end: date):
    confirmed = {"approved", "handed_over"}
    return db.scalar(select(Booking.id).where(
        Booking.product_id == product_id, Booking.status.in_(confirmed),
        Booking.start_date < end, Booking.end_date > start
    )) is not None


async def save_image(upload: UploadFile):
    if not upload.filename or upload.content_type not in ALLOWED_IMAGE_TYPES:
        return None
    suffix = Path(upload.filename).suffix.lower()
    if suffix not in ALLOWED_IMAGE_EXTENSIONS:
        return None
    data = await upload.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        return None
    filename = f"{secrets.token_hex(16)}{suffix}"
    (UPLOAD_DIR / filename).write_bytes(data)
    return filename


@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    products = db.scalars(select(Product).where(Product.is_active, Product.is_available).order_by(Product.created_at.desc()).limit(12)).all()
    categories = db.scalars(select(Product.category).distinct().order_by(Product.category)).all()
    return render(request, "home.html", products=products, categories=categories)


@app.get("/help", response_class=HTMLResponse)
def help_page(request: Request, q: str = "", embed: bool = False):
    reply = answer_question(q)
    question = reply["question"] if reply else ""
    return render(request, "help.html", question=question, reply=reply,
                  suggestions=QUICK_QUESTIONS, embed=embed)


@app.get("/dashboard")
def dashboard(request: Request, db: Session = Depends(get_db)):
    user = user_from_session(request, db)
    if not user:
        return redirect("/login")
    if user.role == "owner":
        products = db.scalars(select(Product).where(Product.owner_id == user.id).order_by(Product.id.desc())).all()
        all_bookings = db.scalars(
            select(Booking).join(Product)
            .where(Product.owner_id == user.id)
            .options(joinedload(Booking.product), joinedload(Booking.renter))
            .order_by(Booking.id.desc())
        ).all()
        counts: dict[str, int] = {}
        for booking in all_bookings:
            counts[booking.status] = counts.get(booking.status, 0) + 1
        status = request.query_params.get("status", "")
        if status not in dict(OWNER_BOOKING_TABS):
            status = ""
        visible = [booking for booking in all_bookings if not status or booking.status == status]
        return render(request, "owner/dashboard.html", products=products, bookings=visible,
                      incoming=[booking for booking in all_bookings if booking.status == "pending"],
                      pending_count=counts.get("pending", 0),
                      active_count=counts.get("approved", 0) + counts.get("handed_over", 0),
                      completed_count=counts.get("returned", 0), total_bookings=len(all_bookings),
                      booking_tabs=OWNER_BOOKING_TABS, booking_counts=counts, status=status,
                      dashboard_user=user)
    if user.role == "renter":
        rows = db.scalars(select(Booking).where(Booking.renter_id == user.id).options(joinedload(Booking.product)).order_by(Booking.id.desc())).all()
        pending = sum(1 for row in rows if row.status == "pending")
        active = sum(1 for row in rows if row.status in {"approved", "handed_over"})
        completed = sum(1 for row in rows if row.status == "returned")
        return render(request, "renter/dashboard.html", bookings=rows[:6],
                      total_count=len(rows), pending_count=pending,
                      active_count=active, completed_count=completed)
    return redirect("/admin")


@app.get("/register/{role}", response_class=HTMLResponse)
def register_form(request: Request, role: str):
    if role not in {"owner", "renter"}:
        return HTMLResponse("Not found", status_code=404)
    return render(request, "auth/register.html", register_role=role)


@app.post("/register/{role}")
def register(request: Request, role: str, email: str = Form(...), password: str = Form(...),
             full_name: str = Form(...), phone: str = Form(""), location: str = Form(""),
             csrf: str = Form(""), db: Session = Depends(get_db)):
    if role not in {"owner", "renter"} or not post_ok(request, csrf):
        return HTMLResponse("Invalid request", status_code=400)
    email = email.strip().lower()
    if len(password) < 8 or not email or db.scalar(select(User).where(User.email == email)):
        return fail(request, f"/register/{role}", "Use a unique email and a password of at least 8 characters.",
                    {"email": email, "full_name": full_name, "phone": phone, "location": location})
    user = User(email=email, password_hash=hash_password(password), full_name=full_name.strip(), role=role)
    db.add(user)
    db.flush()
    if role == "owner":
        db.add(OwnerProfile(user_id=user.id, phone=phone.strip(), location=location.strip()))
    else:
        db.add(RenterProfile(user_id=user.id, phone=phone.strip(), location=location.strip()))
    db.commit()
    return redirect("/login")


@app.get("/login", response_class=HTMLResponse)
def login_form(request: Request):
    return render(request, "auth/login.html")


@app.post("/login")
def login(request: Request, email: str = Form(...), password: str = Form(...),
          csrf: str = Form(""), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == email.strip().lower()))
    if not post_ok(request, csrf) or not user or not user.is_active or not verify_password(password, user.password_hash):
        return fail(request, "/login", "Invalid credentials or inactive account.", {"email": email})
    request.session.clear()
    request.session["user_id"] = user.id
    request.session["role"] = user.role
    request.session["full_name"] = user.full_name
    request.session["email"] = user.email
    return redirect("/")


@app.post("/logout")
def logout(request: Request, csrf: str = Form("")):
    if not post_ok(request, csrf):
        return HTMLResponse("Invalid CSRF token", status_code=400)
    request.session.clear()
    return redirect("/")


@app.get("/owner/products", response_class=HTMLResponse)
def owner_products(request: Request, db: Session = Depends(get_db)):
    user = require_user(request, db, "owner")
    if not user:
        return redirect("/login")
    products = db.scalars(select(Product).where(Product.owner_id == user.id).order_by(Product.id.desc())).all()
    return render(request, "owner/products.html", products=products)


@app.get("/profile", response_class=HTMLResponse)
def profile(request: Request, db: Session = Depends(get_db)):
    user = user_from_session(request, db)
    if not user:
        return redirect("/login")
    return render(request, "profile.html", user=user, profile=user.owner_profile or user.renter_profile)


@app.get("/profile/edit", response_class=HTMLResponse)
def profile_edit_form(request: Request, db: Session = Depends(get_db)):
    user = user_from_session(request, db)
    if not user:
        return redirect("/login")
    return render(request, "profile_edit.html", user=user, profile=user.owner_profile or user.renter_profile)


@app.post("/profile/edit")
def profile_edit(request: Request, full_name: str = Form(...), phone: str = Form(""),
                 location: str = Form(""), bio: str = Form(""), csrf: str = Form(""),
                 db: Session = Depends(get_db)):
    user = user_from_session(request, db)
    if not user or not post_ok(request, csrf):
        return HTMLResponse("Unauthorized or invalid CSRF token", status_code=403)
    user.full_name = full_name.strip()
    profile = user.owner_profile or user.renter_profile
    if profile:
        profile.phone, profile.location = phone.strip(), location.strip()
        if user.role == "owner":
            profile.bio = bio.strip()
    db.commit()
    request.session["full_name"] = user.full_name
    request.session["email"] = user.email
    return redirect("/profile")


@app.get("/owner/products/new", response_class=HTMLResponse)
def new_product_form(request: Request, db: Session = Depends(get_db)):
    if not require_user(request, db, "owner"):
        return redirect("/login")
    return render(request, "owner/product_form.html", product=None, max_upload_bytes=MAX_UPLOAD_BYTES)


@app.post("/owner/products/new")
async def new_product(request: Request, name: str = Form(...), category: str = Form(...),
                      description: str = Form(...), daily_price: str = Form(...),
                      rate_unit: str = Form("day"),
                      pickup_location: str = Form(...), condition: str = Form(...),
                      image: UploadFile = File(...), csrf: str = Form(""),
                      db: Session = Depends(get_db)):
    user = require_user(request, db, "owner")
    if not user or not post_ok(request, csrf):
        return HTMLResponse("Unauthorized or invalid CSRF token", status_code=403)
    values = {"name": name, "category": category, "description": description,
              "daily_price": daily_price, "rate_unit": rate_unit,
              "pickup_location": pickup_location, "condition": condition}
    if rate_unit != "day":
        return fail(request, "/owner/products/new", "Only daily rental pricing is supported.", values)
    try:
        price = Decimal(daily_price)
        if price <= 0:
            raise InvalidOperation
    except InvalidOperation:
        return fail(request, "/owner/products/new", "Daily price must be positive.", values)
    image_path = await save_image(image)
    if not image_path:
        return fail(request, "/owner/products/new", "Upload a valid JPG, PNG, or WebP image under the size limit.", values)
    db.add(Product(owner_id=user.id, name=name.strip(), category=category.strip(), description=description.strip(),
                   daily_price=price, rate_unit=rate_unit, pickup_location=pickup_location.strip(), condition=condition.strip(),
                   image_path=image_path))
    db.commit()
    return redirect("/owner/products")


def owned_product(request: Request, db: Session, product_id: int):
    user = require_user(request, db, "owner")
    product = db.get(Product, product_id)
    if not user or not product or product.owner_id != user.id:
        return None
    return product


@app.get("/owner/products/{product_id}/edit", response_class=HTMLResponse)
def edit_product_form(request: Request, product_id: int, db: Session = Depends(get_db)):
    product = owned_product(request, db, product_id)
    return render(request, "owner/product_form.html", product=product, max_upload_bytes=MAX_UPLOAD_BYTES) if product else redirect("/owner/products")


@app.post("/owner/products/{product_id}/edit")
async def edit_product(request: Request, product_id: int, name: str = Form(...), category: str = Form(...),
                       description: str = Form(...), daily_price: str = Form(...),
                       rate_unit: str = Form("day"),
                       pickup_location: str = Form(...), condition: str = Form(...),
                       image: UploadFile | None = File(None), csrf: str = Form(""),
                       db: Session = Depends(get_db)):
    product = owned_product(request, db, product_id)
    if not product or not post_ok(request, csrf):
        return HTMLResponse("Unauthorized or invalid CSRF token", status_code=403)
    values = {"name": name, "category": category, "description": description,
              "daily_price": daily_price, "rate_unit": rate_unit,
              "pickup_location": pickup_location, "condition": condition}
    if rate_unit != "day":
        return fail(request, f"/owner/products/{product_id}/edit", "Only daily rental pricing is supported.", values)
    try:
        price = Decimal(daily_price)
        if price <= 0:
            raise InvalidOperation
    except InvalidOperation:
        return fail(request, f"/owner/products/{product_id}/edit", "Daily price must be positive.", values)
    product.name, product.category, product.description = name.strip(), category.strip(), description.strip()
    product.daily_price, product.rate_unit = price, rate_unit
    product.pickup_location, product.condition = pickup_location.strip(), condition.strip()
    if image and image.filename:
        path = await save_image(image)
        if not path:
            return fail(request, f"/owner/products/{product_id}/edit", "Invalid image upload.")
        product.image_path = path
    db.commit()
    return redirect("/owner/products")


@app.post("/owner/products/{product_id}/availability")
def availability(request: Request, product_id: int, csrf: str = Form(""),
                  db: Session = Depends(get_db)):
    product = owned_product(request, db, product_id)
    if not product or not post_ok(request, csrf):
        return HTMLResponse("Unauthorized or invalid CSRF token", status_code=403)
    product.is_available = not product.is_available
    db.commit()
    return redirect("/owner/products")


@app.post("/owner/products/{product_id}/deactivate")
def deactivate_product(request: Request, product_id: int, csrf: str = Form(""),
                       db: Session = Depends(get_db)):
    product = owned_product(request, db, product_id)
    if not product or not post_ok(request, csrf):
        return HTMLResponse("Unauthorized or invalid CSRF token", status_code=403)
    product.is_active = False
    product.is_available = False
    db.commit()
    return redirect("/owner/products")


PRICE_RANGES = {
    "under-500": (None, Decimal("500")),
    "500-1000": (Decimal("500"), Decimal("1000")),
    "1000-2000": (Decimal("1000"), Decimal("2000")),
    "2000-plus": (Decimal("2000"), None),
}
BOOKING_STATUS_TABS = [
    ("pending", "Pending"),
    ("approved", "Approved"),
    ("handed_over", "Ongoing"),
    ("returned", "Completed"),
    ("rejected", "Rejected"),
]
OWNER_BOOKING_TABS = [
    ("", "All Bookings"),
    ("pending", "Pending"),
    ("approved", "Approved"),
    ("handed_over", "Ongoing"),
    ("returned", "Completed"),
    ("rejected", "Rejected"),
]


@app.get("/products", response_class=HTMLResponse)
def products(request: Request, q: str = "", category: str = "", location: str = "",
             price: str = "", availability: str = "available",
             db: Session = Depends(get_db)):
    query = select(Product).options(joinedload(Product.owner)).where(Product.is_active)
    if availability != "any":
        query = query.where(Product.is_available)
    if q:
        query = query.where(Product.name.ilike(f"%{q.strip()}%"))
    if category:
        query = query.where(Product.category == category.strip())
    if location:
        query = query.where(Product.pickup_location.ilike(f"%{location.strip()}%"))
    if price in PRICE_RANGES:
        low, high = PRICE_RANGES[price]
        if low is not None:
            query = query.where(Product.daily_price >= low)
        if high is not None:
            query = query.where(Product.daily_price <= high)
    rows = db.scalars(query.order_by(Product.id.desc())).all()
    categories = db.scalars(select(Product.category).distinct().order_by(Product.category)).all()
    return render(request, "products/list.html", products=rows, categories=categories,
                  q=q, category=category, location=location, price=price,
                  availability=availability)


@app.get("/products/{product_id}", response_class=HTMLResponse)
def product_detail(request: Request, product_id: int, db: Session = Depends(get_db)):
    product = db.scalar(select(Product).options(joinedload(Product.owner)).where(Product.id == product_id, Product.is_active))
    if not product:
        return HTMLResponse("Product not found", status_code=404)
    user = user_from_session(request, db)
    my_bookings = []
    if user and user.role == "renter":
        my_bookings = db.scalars(
            select(Booking).where(Booking.product_id == product.id, Booking.renter_id == user.id)
            .order_by(Booking.id.desc())
        ).all()
    return render(request, "products/detail.html", product=product, today=date.today(),
                  my_bookings=my_bookings)


@app.get("/products/{product_id}/book", response_class=HTMLResponse)
def book_page(request: Request, product_id: int, db: Session = Depends(get_db)):
    product = db.scalar(select(Product).options(joinedload(Product.owner)).where(Product.id == product_id, Product.is_active))
    if not product:
        return HTMLResponse("Product not found", status_code=404)
    user = user_from_session(request, db)
    if not user:
        return redirect("/login")
    if user.role != "renter":
        return redirect(f"/products/{product_id}")
    my_bookings = db.scalars(
        select(Booking).where(Booking.product_id == product.id, Booking.renter_id == user.id)
        .order_by(Booking.id.desc())
    ).all()
    saved = request.session.get("form_values") or {}
    default_start = date.today() + timedelta(days=1)
    default_end = default_start + timedelta(days=3)
    try:
        est_start = date.fromisoformat(saved["start_date"])
        est_end = date.fromisoformat(saved["end_date"])
        if est_start < date.today() or est_end <= est_start:
            raise ValueError
    except (KeyError, ValueError):
        est_start, est_end = default_start, default_end
    est_days = (est_end - est_start).days
    est_total = product.daily_price * est_days
    return render(request, "products/book.html", product=product, today=date.today(),
                  my_bookings=my_bookings, default_start=default_start, default_end=default_end,
                  est_days=est_days, est_total=est_total)


@app.post("/products/{product_id}/book")
def book_product(request: Request, product_id: int, start_date: str = Form(...), end_date: str = Form(...),
                 csrf: str = Form(""), db: Session = Depends(get_db)):
    user = require_user(request, db, "renter")
    product = db.get(Product, product_id)
    dates = parse_dates(start_date, end_date)
    if not user:
        return redirect("/login")
    dates_values = {"start_date": start_date, "end_date": end_date}
    if not post_ok(request, csrf) or not product or not product.is_active or not product.is_available:
        return HTMLResponse("Invalid request", status_code=400)
    if product.owner_id == user.id:
        return fail(request, f"/products/{product_id}/book", "Owners cannot rent their own products.", dates_values)
    if not dates:
        return fail(request, f"/products/{product_id}/book",
                    "End date must be after today and after start date.", dates_values)
    start, end = dates
    if overlap_exists(db, product.id, start, end):
        return fail(request, f"/products/{product_id}/book",
                    "Those dates overlap a confirmed booking.", dates_values)
    days = (end - start).days
    db.add(Booking(product_id=product.id, renter_id=user.id, start_date=start, end_date=end,
                   rental_days=days, total_price=product.daily_price * days, status="pending"))
    db.commit()
    return redirect("/bookings")


@app.get("/bookings", response_class=HTMLResponse)
def bookings(request: Request, status: str = "", db: Session = Depends(get_db)):
    user = user_from_session(request, db)
    if not user:
        return redirect("/login")
    if user.role == "owner":
        rows = db.scalars(select(Booking).join(Product).where(Product.owner_id == user.id).options(joinedload(Booking.product), joinedload(Booking.renter)).order_by(Booking.id.desc())).all()
    else:
        rows = db.scalars(select(Booking).where(Booking.renter_id == user.id).options(joinedload(Booking.product)).order_by(Booking.id.desc())).all()
    counts: dict[str, int] = {}
    for row in rows:
        counts[row.status] = counts.get(row.status, 0) + 1
    if status in dict(BOOKING_STATUS_TABS):
        rows = [row for row in rows if row.status == status]
    else:
        status = ""
    return render(request, "bookings.html", bookings=rows, status=status,
                  status_tabs=BOOKING_STATUS_TABS, counts=counts)


def owner_booking(request: Request, db: Session, booking_id: int):
    user = require_user(request, db, "owner")
    booking = db.scalar(select(Booking).options(joinedload(Booking.product)).where(Booking.id == booking_id))
    return booking if user and booking and booking.product.owner_id == user.id else None


@app.post("/bookings/{booking_id}/decision")
def booking_decision(request: Request, booking_id: int, decision: str = Form(...), csrf: str = Form(""),
                     db: Session = Depends(get_db)):
    booking = owner_booking(request, db, booking_id)
    if not booking or not post_ok(request, csrf):
        return HTMLResponse("Unauthorized or invalid CSRF token", status_code=403)
    if booking.status != "pending" or decision not in {"approved", "rejected"}:
        return fail(request, "/bookings", "That booking cannot be decided.")
    db.rollback()
    with db.begin():
        booking = db.scalar(select(Booking).options(joinedload(Booking.product)).where(Booking.id == booking_id))
        if not booking or booking.product.owner_id != user_from_session(request, db).id:
            return HTMLResponse("Unauthorized booking", status_code=403)
        if booking.status != "pending":
            return fail(request, "/bookings", "That booking cannot be decided.")
        if decision == "approved" and overlap_exists(db, booking.product_id, booking.start_date, booking.end_date):
            return fail(request, "/bookings", "The dates now overlap another confirmed booking.")
        booking.status = decision
    return redirect("/bookings")


@app.post("/bookings/{booking_id}/handover")
def handover(request: Request, booking_id: int, csrf: str = Form(""), db: Session = Depends(get_db)):
    booking = owner_booking(request, db, booking_id)
    if not booking or not post_ok(request, csrf):
        return HTMLResponse("Unauthorized or invalid CSRF token", status_code=403)
    if booking.status != "approved":
        return fail(request, "/bookings", "Only approved bookings can be handed over.")
    booking.status = "handed_over"
    db.commit()
    return redirect("/bookings")


@app.post("/bookings/{booking_id}/returned")
def returned(request: Request, booking_id: int, csrf: str = Form(""), db: Session = Depends(get_db)):
    booking = owner_booking(request, db, booking_id)
    if not booking or not post_ok(request, csrf):
        return HTMLResponse("Unauthorized or invalid CSRF token", status_code=403)
    if booking.status != "handed_over":
        return fail(request, "/bookings", "Only handed-over bookings can be returned.")
    booking.status = "returned"
    db.commit()
    return redirect("/bookings")


@app.get("/admin", response_class=HTMLResponse)
def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    user = require_user(request, db, "admin")
    if not user:
        return redirect("/login")
    users = db.scalars(select(User).order_by(User.id.desc())).all()
    products = db.scalars(select(Product).options(joinedload(Product.owner)).order_by(Product.id.desc())).all()
    reports = db.scalars(select(Report).options(joinedload(Report.product)).where(Report.status == "open")).all()
    return render(request, "admin.html", users=users, products=products, reports=reports)


@app.post("/admin/products/{product_id}/moderate")
def moderate(request: Request, product_id: int, action: str = Form(...), csrf: str = Form(""),
             db: Session = Depends(get_db)):
    if not require_user(request, db, "admin") or not post_ok(request, csrf):
        return HTMLResponse("Unauthorized or invalid CSRF token", status_code=403)
    product = db.get(Product, product_id)
    if not product or action not in {"approve", "deactivate", "remove"}:
        return HTMLResponse("Invalid moderation request", status_code=400)
    product.is_active = action == "approve"
    if action == "remove":
        product.is_active = False
    db.commit()
    return redirect("/admin")


@app.post("/admin/users/{user_id}/toggle")
def toggle_user(request: Request, user_id: int, csrf: str = Form(""),
                db: Session = Depends(get_db)):
    admin = require_user(request, db, "admin")
    user = db.get(User, user_id)
    if not admin or not post_ok(request, csrf) or not user or user.role == "admin":
        return HTMLResponse("Unauthorized or invalid request", status_code=403)
    user.is_active = not user.is_active
    db.commit()
    return redirect("/admin")


@app.post("/products/{product_id}/report")
def report_product(request: Request, product_id: int, reason: str = Form(...),
                   csrf: str = Form(""), db: Session = Depends(get_db)):
    if not user_from_session(request, db) or not post_ok(request, csrf):
        return HTMLResponse("Unauthorized or invalid request", status_code=403)
    if not db.get(Product, product_id) or not reason.strip():
        return HTMLResponse("Invalid report", status_code=400)
    db.add(Report(product_id=product_id, reason=reason.strip()))
    db.commit()
    return fail(request, f"/products/{product_id}", "Report submitted for admin review.")
