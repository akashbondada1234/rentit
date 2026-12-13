from datetime import date, timedelta

from app.main import parse_dates
from app.security import hash_password, verify_password


def test_passwords_are_hashed_and_verifiable():
    encoded = hash_password("correct-password")
    assert encoded != "correct-password"
    assert verify_password("correct-password", encoded)
    assert not verify_password("wrong-password", encoded)


def test_booking_date_rules():
    tomorrow = date.today() + timedelta(days=1)
    assert parse_dates(tomorrow.isoformat(), (tomorrow + timedelta(days=2)).isoformat())
    assert parse_dates(date.today().isoformat(), tomorrow.isoformat())
    assert parse_dates(date.today().isoformat(), date.today().isoformat()) is None
    assert parse_dates((date.today() - timedelta(days=1)).isoformat(), tomorrow.isoformat()) is None
    assert parse_dates(tomorrow.isoformat(), date.today().isoformat()) is None
