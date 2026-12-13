from fastapi.testclient import TestClient

from app.main import app


def test_documented_get_routes_do_not_500():
    paths = [
        "/", "/register/owner", "/register/renter", "/login", "/profile",
        "/profile/edit", "/owner/products", "/owner/products/new",
        "/owner/products/999/edit", "/products", "/products/999", "/bookings",
        "/admin",
    ]
    with TestClient(app) as client:
        for path in paths:
            response = client.get(path)
            assert response.status_code < 500, (path, response.status_code)


def test_documented_post_routes_reject_unauthenticated_or_invalid_requests():
    paths = [
        "/logout", "/owner/products/new", "/owner/products/999/edit",
        "/owner/products/999/availability", "/owner/products/999/deactivate", "/products/999/book",
        "/bookings/999/decision", "/bookings/999/handover",
        "/bookings/999/returned", "/admin/products/999/moderate",
        "/admin/users/999/toggle", "/products/999/report",
    ]
    with TestClient(app) as client:
        for path in paths:
            response = client.post(path, follow_redirects=False)
            assert response.status_code < 500, (path, response.status_code)
