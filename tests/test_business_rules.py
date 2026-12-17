"""End-to-end tests for the business rules listed in the DOCX.

Each test uses an isolated in-memory database and the real FastAPI routes, so
the checks exercise authentication, CSRF, ownership, validation, date pricing,
overlap prevention, status transitions, upload handling, and discovery filters.
"""

import re
from datetime import date, timedelta
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Booking, OwnerProfile, Product, RenterProfile, User
from app.security import hash_password

CSRF_RE = re.compile(r'name="csrf" value="([^"]+)"')
PASSWORD = "password123"


@pytest.fixture
def env():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)

    def override_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db

    class Env:
        pass

    e = Env()
    e.Session = TestingSession
    e.owner = make_user(TestingSession, "owner@test.local", "owner", "Owner One")
    e.other_owner = make_user(TestingSession, "owner2@test.local", "owner", "Owner Two")
    e.renter = make_user(TestingSession, "renter@test.local", "renter", "Renter One")
    e.admin = make_user(TestingSession, "admin@test.local", "admin", "Administrator")
    e.product = make_product(TestingSession, e.owner)
    e.second_product = make_product(
        TestingSession, e.other_owner, name="City Bicycle", category="Sports",
        location="Pune", price="50",
    )
    e.client = TestClient(app)
    yield e

    app.dependency_overrides.pop(get_db, None)
    Base.metadata.drop_all(engine)
    engine.dispose()


def make_user(Session, email, role, name):
    db = Session()
    try:
        user = User(email=email, password_hash=hash_password(PASSWORD), role=role, full_name=name)
        db.add(user)
        db.flush()
        db.add(OwnerProfile(user_id=user.id) if role == "owner" else RenterProfile(user_id=user.id))
        db.commit()
        db.refresh(user)
        return user
    finally:
        db.close()


def make_product(Session, owner, name="Canon Camera Kit", category="Cameras",
                 location="Hyderabad", price="100"):
    db = Session()
    try:
        product = Product(
            owner_id=owner.id, name=name, category=category, description="Test listing",
            daily_price=Decimal(price), pickup_location=location, condition="Good",
            image_path="catalog/photos/camera.jpg",
        )
        db.add(product)
        db.commit()
        db.refresh(product)
        return product
    finally:
        db.close()


def make_booking(Session, product, renter, start, end, status="pending"):
    db = Session()
    try:
        booking = Booking(
            product_id=product.id, renter_id=renter.id, start_date=start, end_date=end,
            rental_days=(end - start).days, total_price=Decimal(product.daily_price) * (end - start).days,
            status=status,
        )
        db.add(booking)
        db.commit()
        db.refresh(booking)
        return booking
    finally:
        db.close()


def get_token(client, path="/login"):
    response = client.get(path)
    match = CSRF_RE.search(response.text)
    assert match, f"No CSRF token rendered at {path}"
    return match.group(1)


def login(client, user):
    token = get_token(client, "/login")
    response = client.post(
        "/login",
        data={"email": user.email, "password": PASSWORD, "csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 303, response.text
    return get_token(client, "/")


def dates(offset_start=2, length=3):
    start = date.today() + timedelta(days=offset_start)
    return start, start + timedelta(days=length)


def booking_count(env):
    db = env.Session()
    try:
        return db.scalar(select(func.count()).select_from(Booking))
    finally:
        db.close()


def booking_status(env, booking_id):
    db = env.Session()
    try:
        return db.get(Booking, booking_id).status
    finally:
        db.close()


def test_renter_booking_calculates_days_and_total(env):
    login(env.client, env.renter)
    token = get_token(env.client, "/")
    start, end = dates()
    response = env.client.post(
        f"/products/{env.product.id}/book",
        data={"start_date": start.isoformat(), "end_date": end.isoformat(), "csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/bookings"
    db = env.Session()
    try:
        booking = db.scalar(select(Booking))
        assert booking.rental_days == 3
        assert booking.total_price == Decimal("300.00")
        assert booking.status == "pending"
    finally:
        db.close()


def test_owner_cannot_rent_own_product(env):
    login(env.client, env.owner)
    token = get_token(env.client, "/")
    start, end = dates()
    response = env.client.post(
        f"/products/{env.product.id}/book",
        data={"start_date": start.isoformat(), "end_date": end.isoformat(), "csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/login"
    assert booking_count(env) == 0


def test_past_start_date_is_rejected(env):
    login(env.client, env.renter)
    token = get_token(env.client, "/")
    response = env.client.post(
        f"/products/{env.product.id}/book",
        data={
            "start_date": (date.today() - timedelta(days=1)).isoformat(),
            "end_date": (date.today() + timedelta(days=3)).isoformat(),
            "csrf": token,
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert booking_count(env) == 0


def test_end_date_must_be_after_start_date(env):
    login(env.client, env.renter)
    token = get_token(env.client, "/")
    start = date.today() + timedelta(days=3)
    response = env.client.post(
        f"/products/{env.product.id}/book",
        data={"start_date": start.isoformat(), "end_date": start.isoformat(), "csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert booking_count(env) == 0


def test_overlapping_confirmed_booking_is_rejected(env):
    start, end = dates()
    make_booking(env.Session, env.product, env.renter, start, end, status="approved")
    login(env.client, env.renter)
    token = get_token(env.client, "/")
    response = env.client.post(
        f"/products/{env.product.id}/book",
        data={
            "start_date": (start + timedelta(days=1)).isoformat(),
            "end_date": (end + timedelta(days=1)).isoformat(),
            "csrf": token,
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert booking_count(env) == 1


def test_missing_or_invalid_csrf_is_rejected(env):
    login(env.client, env.renter)
    start, end = dates()
    for token in ("", "wrong-token"):
        response = env.client.post(
            f"/products/{env.product.id}/book",
            data={"start_date": start.isoformat(), "end_date": end.isoformat(), "csrf": token},
            follow_redirects=False,
        )
        assert response.status_code == 400
    assert booking_count(env) == 0


def test_owner_cannot_edit_or_decide_on_another_owners_records(env):
    booking = make_booking(env.Session, env.product, env.renter, *dates())
    login(env.client, env.other_owner)
    token = get_token(env.client, "/")
    edit = env.client.post(
        f"/owner/products/{env.product.id}/edit",
        data={
            "name": "Hijacked", "category": "Cameras", "description": "x",
            "daily_price": "1", "rate_unit": "day", "pickup_location": "x",
            "condition": "Good", "csrf": token,
        },
        follow_redirects=False,
    )
    decision = env.client.post(
        f"/bookings/{booking.id}/decision",
        data={"decision": "approved", "csrf": token},
        follow_redirects=False,
    )
    assert edit.status_code == 403
    assert decision.status_code == 403
    assert booking_status(env, booking.id) == "pending"


def test_renter_cannot_make_booking_decision(env):
    booking = make_booking(env.Session, env.product, env.renter, *dates())
    login(env.client, env.renter)
    token = get_token(env.client, "/")
    response = env.client.post(
        f"/bookings/{booking.id}/decision",
        data={"decision": "approved", "csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 403
    assert booking_status(env, booking.id) == "pending"


def test_home_page_exposes_get_discovery_form(env):
    response = env.client.get("/")
    assert response.status_code == 200
    assert 'action="/products"' in response.text
    for field in ('name="q"', 'name="category"', 'name="location"'):
        assert field in response.text


def test_owner_dashboard_shows_incoming_request_actions(env):
    make_booking(env.Session, env.product, env.renter, *dates())
    login(env.client, env.owner)
    response = env.client.get("/dashboard")
    assert response.status_code == 200
    assert "Booking Requests" in response.text
    assert "Canon Camera Kit" in response.text
    assert "Renter One" in response.text
    assert "Approve" in response.text
    assert "Reject" in response.text
    assert "Add New Listing" in response.text


def test_product_detail_shows_availability_and_pricing_guidance(env):
    response = env.client.get(f"/products/{env.product.id}")
    assert response.status_code == 200
    assert "Available for rent" in response.text
    assert "end date is exclusive" in response.text
    assert "daily rate × rental days" in response.text
    assert "Booking States" in response.text
    assert "Handed over" in response.text


def test_owner_dashboard_has_workspace_sidebar_and_stats(env):
    login(env.client, env.owner)
    response = env.client.get("/dashboard")
    assert response.status_code == 200
    assert "Workspace" in response.text
    assert 'href="/owner/products"' in response.text
    assert "Add New Listing" in response.text
    for label in ("Active Listings", "Booking Requests", "Ongoing Rentals", "Completed Rentals"):
        assert label in response.text


def test_workspace_sidebar_persists_across_workspace_pages(env):
    login(env.client, env.owner)
    for path in ("/dashboard", "/owner/products", "/owner/products/new", "/bookings", "/profile", "/profile/edit"):
        response = env.client.get(path)
        assert response.status_code == 200
        assert '<aside class="dash-side">' in response.text, path
        for label in ("Dashboard", "My Listings", "Bookings", "Add Listing", "My Profile", "Settings", "Logout"):
            assert label in response.text, (path, label)
    renter_client = TestClient(app)
    login(renter_client, env.renter)
    for path in ("/dashboard", "/bookings", "/profile", "/profile/edit"):
        response = renter_client.get(path)
        assert response.status_code == 200
        assert '<aside class="dash-side">' in response.text, path
        assert "Browse Listings" in response.text
        assert "My Listings" not in response.text


def test_price_and_availability_discovery_filters(env):
    db = env.Session()
    try:
        db.add(Product(
            owner_id=env.owner.id, name="Premium Drone Rig", category="Photography",
            description="Expensive kit", daily_price=Decimal("4000"),
            pickup_location="Goa", condition="Like new", image_path="catalog/photos/drone.jpg",
        ))
        db.add(Product(
            owner_id=env.owner.id, name="Paused Projector", category="Events",
            description="Temporarily paused", daily_price=Decimal("300"),
            pickup_location="Goa", condition="Good", image_path="catalog/photos/projector.jpg",
            is_available=False,
        ))
        db.commit()
    finally:
        db.close()

    budget = env.client.get("/products?price=under-500")
    assert "Canon Camera Kit" in budget.text
    assert "Premium Drone Rig" not in budget.text

    premium = env.client.get("/products?price=2000-plus")
    assert "Premium Drone Rig" in premium.text
    assert "Canon Camera Kit" not in premium.text

    assert "Paused Projector" not in env.client.get("/products").text
    with_paused = env.client.get("/products?availability=any")
    assert "Paused Projector" in with_paused.text
    assert "Paused" in with_paused.text


def test_booking_status_tabs_filter_bookings(env):
    pending = make_booking(env.Session, env.product, env.renter, *dates(), status="pending")
    done = make_booking(env.Session, env.product, env.renter,
                        date.today() - timedelta(days=10), date.today() - timedelta(days=8),
                        status="returned")
    login(env.client, env.owner)

    everything = env.client.get("/bookings")
    assert everything.status_code == 200
    assert "All" in everything.text
    assert 'href="/bookings?status=returned"' in everything.text
    assert everything.text.count("<tr>") >= 2

    only_returned = env.client.get("/bookings?status=returned")
    assert "Mark returned" not in only_returned.text
    assert "status-returned" in only_returned.text
    assert "status-pending" not in only_returned.text
    assert "Canon Camera Kit" in only_returned.text

    only_pending = env.client.get("/bookings?status=pending")
    assert "Approve" in only_pending.text
    assert "status-pending" in only_pending.text
    assert "status-returned" not in only_pending.text


def test_renter_sees_their_bookings_for_item(env):
    make_booking(env.Session, env.product, env.renter, *dates(), status="approved")
    login(env.client, env.renter)
    response = env.client.get(f"/products/{env.product.id}")
    assert response.status_code == 200
    assert "Your Bookings for this Item" in response.text
    assert "status-approved" in response.text


def test_booking_request_page_renders_for_renter_only(env):
    guest = env.client.get(f"/products/{env.product.id}/book", follow_redirects=False)
    assert guest.status_code == 303
    assert guest.headers["location"] == "/login"

    login(env.client, env.owner)
    owner = env.client.get(f"/products/{env.product.id}/book", follow_redirects=False)
    assert owner.status_code == 303
    assert owner.headers["location"] == f"/products/{env.product.id}"

    login(env.client, env.renter)
    page = env.client.get(f"/products/{env.product.id}/book")
    assert page.status_code == 200
    assert "Request a Booking" in page.text
    assert "Booking Details" in page.text
    assert "Booking States" in page.text
    assert f'action="/products/{env.product.id}/book"' in page.text


def test_validation_errors_preserve_submitted_values(env):
    token = get_token(env.client, "/login")
    response = env.client.post(
        "/login",
        data={"email": "someone@test.local", "password": "wrong-password", "csrf": token},
        follow_redirects=True,
    )
    assert 'value="someone@test.local"' in response.text

    login(env.client, env.owner)
    token = get_token(env.client, "/")
    form = {
        "name": "Keep My Listing", "category": "Cameras", "description": "Draft",
        "daily_price": "-5", "rate_unit": "day", "pickup_location": "Hyderabad",
        "condition": "Good", "csrf": token,
    }
    response = env.client.post(
        "/owner/products/new",
        data=form,
        files={"image": ("photo.png", b"\x89PNG\r\n\x1a\nx", "image/png")},
        follow_redirects=True,
    )
    assert 'value="Keep My Listing"' in response.text


def test_owner_sees_decision_controls_for_pending_booking(env):
    make_booking(env.Session, env.product, env.renter, *dates())
    login(env.client, env.owner)
    response = env.client.get("/bookings")
    assert response.status_code == 200
    assert "Approve" in response.text
    assert "Reject" in response.text


def test_handover_requires_approved_status(env):
    booking = make_booking(env.Session, env.product, env.renter, *dates(), status="pending")
    login(env.client, env.owner)
    token = get_token(env.client, "/")
    response = env.client.post(
        f"/bookings/{booking.id}/handover",
        data={"csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert booking_status(env, booking.id) == "pending"


def test_return_requires_handed_over_status(env):
    booking = make_booking(env.Session, env.product, env.renter, *dates(), status="approved")
    login(env.client, env.owner)
    token = get_token(env.client, "/")
    response = env.client.post(
        f"/bookings/{booking.id}/returned",
        data={"csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert booking_status(env, booking.id) == "approved"


def test_second_overlapping_request_cannot_be_approved(env):
    start, end = dates()
    first = make_booking(env.Session, env.product, env.renter, start, end)
    second = make_booking(
        env.Session, env.product, env.renter,
        start + timedelta(days=1), end + timedelta(days=1),
    )
    login(env.client, env.owner)
    token = get_token(env.client, "/")
    approve_first = env.client.post(
        f"/bookings/{first.id}/decision",
        data={"decision": "approved", "csrf": token},
        follow_redirects=False,
    )
    approve_second = env.client.post(
        f"/bookings/{second.id}/decision",
        data={"decision": "approved", "csrf": token},
        follow_redirects=False,
    )
    assert approve_first.status_code == 303
    assert approve_second.status_code == 303
    assert booking_status(env, first.id) == "approved"
    assert booking_status(env, second.id) == "pending"


def test_invalid_and_oversized_uploads_are_rejected(env):
    login(env.client, env.owner)
    token = get_token(env.client, "/")
    form = {
        "name": "New Listing", "category": "Cameras", "description": "x",
        "daily_price": "10", "rate_unit": "day", "pickup_location": "Hyderabad",
        "condition": "Good", "csrf": token,
    }
    bad_type = env.client.post(
        "/owner/products/new",
        data=form,
        files={"image": ("payload.txt", b"not an image", "text/plain")},
        follow_redirects=False,
    )
    oversized = env.client.post(
        "/owner/products/new",
        data=form,
        files={"image": ("large.png", b"\x89PNG\r\n\x1a\n" + b"0" * 6_000_000, "image/png")},
        follow_redirects=False,
    )
    assert bad_type.status_code == 303
    assert oversized.status_code == 303
    db = env.Session()
    try:
        assert db.scalar(select(func.count()).select_from(Product).where(Product.name == "New Listing")) == 0
    finally:
        db.close()


def test_non_admin_cannot_moderate(env):
    login(env.client, env.owner)
    token = get_token(env.client, "/")
    response = env.client.post(
        f"/admin/products/{env.product.id}/moderate",
        data={"action": "deactivate", "csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 403


def test_admin_can_moderate_listing(env):
    login(env.client, env.admin)
    token = get_token(env.client, "/")
    response = env.client.post(
        f"/admin/products/{env.product.id}/moderate",
        data={"action": "deactivate", "csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    db = env.Session()
    try:
        assert db.get(Product, env.product.id).is_active is False
    finally:
        db.close()


def test_full_booking_workflow(env):
    login(env.client, env.renter)
    token = get_token(env.client, "/")
    start, end = dates()
    created = env.client.post(
        f"/products/{env.product.id}/book",
        data={"start_date": start.isoformat(), "end_date": end.isoformat(), "csrf": token},
        follow_redirects=False,
    )
    assert created.status_code == 303
    db = env.Session()
    try:
        booking_id = db.scalar(select(Booking.id))
    finally:
        db.close()

    owner_client = TestClient(app)
    token = login(owner_client, env.owner)
    for path, expected in (
        (f"/bookings/{booking_id}/decision", "approved"),
        (f"/bookings/{booking_id}/handover", "handed_over"),
        (f"/bookings/{booking_id}/returned", "returned"),
    ):
        data = {"csrf": token}
        if path.endswith("decision"):
            data["decision"] = "approved"
        response = owner_client.post(path, data=data, follow_redirects=False)
        assert response.status_code == 303
        assert booking_status(env, booking_id) == expected


def test_product_discovery_filters(env):
    response = env.client.get("/products", params={"q": "Canon"})
    assert "Canon Camera Kit" in response.text
    assert "City Bicycle" not in response.text

    response = env.client.get("/products", params={"category": "Sports"})
    assert "City Bicycle" in response.text
    assert "Canon Camera Kit" not in response.text

    response = env.client.get("/products", params={"location": "Hyderabad"})
    assert "Canon Camera Kit" in response.text
    assert "City Bicycle" not in response.text


def test_register_pages_render_their_role_heading(env):
    owner_page = env.client.get("/register/owner")
    assert owner_page.status_code == 200
    assert "Register as Owner." in owner_page.text
    assert "Register as None." not in owner_page.text

    renter_page = env.client.get("/register/renter")
    assert renter_page.status_code == 200
    assert "Register as Renter." in renter_page.text
    assert "Register as None." not in renter_page.text


def test_unknown_path_renders_branded_404_page(env):
    response = env.client.get("/this-page-does-not-exist")
    assert response.status_code == 404
    assert "Page Not Found" in response.text
    assert "This page slipped away." in response.text
    assert 'href="/products"' in response.text



def test_progressive_enhancement_hooks_are_present_but_optional(env):
    home = env.client.get("/")
    assert 'app.js?v=3" defer' in home.text
    assert "<script" in home.text
    assert "data-theme-toggle hidden" in home.text
    assert 'name="theme-color" content="#14342a"' in home.text

    css = env.client.get("/static/style.css")
    assert css.status_code == 200
    assert 'prefers-color-scheme:dark' in css.text
    assert ':root[data-theme="dark"]' in css.text
    assert ':root:not([data-theme="light"])' in css.text

    login_page = env.client.get("/login")
    assert "data-password-toggle" in login_page.text
    assert 'type="button"' in login_page.text
    assert "data-target=\"login-password\"" in login_page.text

    products_page = env.client.get("/products")
    assert "data-auto-submit" in products_page.text
    assert "data-js-only hidden" in products_page.text

    login(env.client, env.renter)
    book_page = env.client.get(f"/products/{env.product.id}/book")
    assert "data-book-form" in book_page.text
    assert "data-est-days" in book_page.text
    assert "data-est-total" in book_page.text
    assert "data-est-warning" in book_page.text

    login(env.client, env.owner)
    form_page = env.client.get("/owner/products/new")
    assert "data-upload-form" in form_page.text
    assert "data-upload-preview" in form_page.text
    assert "data-max-upload" in form_page.text

def test_help_assistant_answers_builtin_topics_and_has_fallback(env):
    page = env.client.get("/help")
    assert page.status_code == 200
    assert "RentIt Help Assistant" in page.text
    assert "How do bookings work?" in page.text
    assert "Built-in guide" in page.text
    assert 'action="/help"' in page.text

    pricing = env.client.get("/help", params={"q": "How is the total price calculated?"})
    assert pricing.status_code == 200
    assert "daily rate" in pricing.text
    assert "rental days" in pricing.text
    assert "How is the total price calculated?" in pricing.text

    overlap = env.client.get("/help", params={"q": "What happens if dates overlap?"})
    assert overlap.status_code == 200
    assert "Approved or Handed Over" in overlap.text
    assert "exclusive end dates" in overlap.text

    upload = env.client.get("/help", params={"q": "How do I upload a listing photo?"})
    assert upload.status_code == 200
    assert "JPG, PNG, or WebP" in upload.text
    assert "5 MB" in upload.text

    own_item = env.client.get("/help", params={"q": "Can I rent my own item?"})
    assert own_item.status_code == 200
    assert "cannot rent their own" in own_item.text

    fallback = env.client.get("/help", params={"q": "zzz unknown banana rocket"})
    assert fallback.status_code == 200
    assert "could not match that" in fallback.text

    home = env.client.get("/")
    assert 'href="/help"' in home.text
    assert "Help" in home.text

def test_help_widget_launcher_and_embed_mode(env):
    home = env.client.get("/")
    assert 'data-help-launcher' in home.text
    assert 'aria-haspopup="dialog"' in home.text
    assert 'aria-controls="help-widget"' in home.text
    assert 'id="help-widget"' in home.text
    assert 'data-help-frame' in home.text
    assert 'data-src="/help?embed=1"' in home.text

    for path in ("/login", "/register/owner", "/register/renter", "/help"):
        page = env.client.get(path)
        assert page.status_code == 200
        assert "data-help-launcher" not in page.text, path

    assert "data-help-launcher" in env.client.get("/products").text

    full_help = env.client.get("/help", params={"q": "How do bookings work?"})
    assert 'name="embed"' not in full_help.text
    assert 'target="_top"' not in full_help.text

    embed = env.client.get("/help", params={"q": "How do bookings work?", "embed": "1"})
    assert embed.status_code == 200
    assert 'class="embed"' in embed.text
    assert '<input type="hidden" name="embed" value="1">' in embed.text
    assert "&amp;embed=1" in embed.text
    assert 'target="_top"' in embed.text
    assert "data-help-launcher" not in embed.text

    login(env.client, env.renter)
    assert "data-help-launcher" in env.client.get("/dashboard").text
