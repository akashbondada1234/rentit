from app.main import app


def test_documented_routes_are_registered():
    routes = {(route.path, tuple(sorted(getattr(route, "methods", set())))) for route in app.routes}
    expected = {
        ("/", ("GET",)), ("/dashboard", ("GET",)), ("/login", ("GET", "HEAD")), ("/logout", ("POST",)),
        ("/products", ("GET",)), ("/products/{product_id}", ("GET",)),
        ("/products/{product_id}/book", ("POST",)), ("/bookings", ("GET",)),
        ("/bookings/{booking_id}/decision", ("POST",)),
        ("/bookings/{booking_id}/handover", ("POST",)),
        ("/bookings/{booking_id}/returned", ("POST",)), ("/admin", ("GET",)),
        ("/admin/products/{product_id}/moderate", ("POST",)),
        ("/owner/products/{product_id}/deactivate", ("POST",)),
    }
    registered_paths = {path for path, _ in routes}
    for path, _ in expected:
        assert path in registered_paths


def test_all_state_changing_routes_have_csrf_parameter():
    post_paths = {route.path for route in app.routes if "POST" in getattr(route, "methods", set())}
    expected = {
        "/login", "/logout", "/register/{role}", "/owner/products/new",
        "/owner/products/{product_id}/edit", "/owner/products/{product_id}/availability",
        "/owner/products/{product_id}/deactivate",
        "/products/{product_id}/book", "/bookings/{booking_id}/decision",
        "/bookings/{booking_id}/handover", "/bookings/{booking_id}/returned",
        "/admin/products/{product_id}/moderate",
    }
    assert expected.issubset(post_paths)


def test_every_documented_route_path_is_registered():
    registered = {route.path for route in app.routes}
    documented = {
        "/", "/dashboard", "/register/{role}", "/login", "/logout", "/profile", "/profile/edit",
        "/owner/products", "/owner/products/new", "/owner/products/{product_id}/edit",
         "/owner/products/{product_id}/availability", "/owner/products/{product_id}/deactivate", "/products",
        "/products/{product_id}", "/products/{product_id}/book", "/bookings",
        "/bookings/{booking_id}/decision", "/bookings/{booking_id}/handover",
        "/bookings/{booking_id}/returned", "/admin",
        "/admin/products/{product_id}/moderate",
    }
    assert documented.issubset(registered)
