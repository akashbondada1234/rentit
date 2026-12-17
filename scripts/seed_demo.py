"""Seed a varied local catalog for screenshots and demonstrations."""
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Booking, OwnerProfile, Product, RenterProfile, User
from app.security import hash_password

PRODUCTS = [
    ("Canon EOS 6D Mark II Camera Kit", "Photography", "Full-frame DSLR kit with standard lens, battery, and carry case for portraits and travel.", "1200.00", "Hyderabad", "Like new", "catalog/photos/camera.jpg"),
    ("PlayStation 5 + GTA V Bundle", "Gaming", "Latest-generation console bundle with controller and GTA V game edition for game nights.", "800.00", "Bengaluru", "Excellent", "catalog/photos/console.jpg"),
    ("Hybrid City Bicycle", "Outdoors", "A lightweight city bike for short commutes and relaxed weekend rides.", "500.00", "Pune", "Good", "catalog/photos/bike.jpg"),
    ("Full-HD Event Projector", "Events", "Full-HD projector for movie nights, presentations, and celebrations.", "1500.00", "Hyderabad", "Like new", "catalog/photos/projector.jpg"),
    ("Skullcandy Premium Audio Bundle", "Audio", "Premium Skullcandy-style wireless audio setup for music, travel, and small gatherings.", "900.00", "Chennai", "Excellent", "catalog/photos/speaker.jpg"),
    ("Fender CD-60S Acoustic Guitar", "Music", "Warm acoustic guitar with a comfortable neck for songwriting, small gigs, and weekend jam sessions.", "450.00", "Mumbai", "Good", "catalog/photos/guitar.jpg"),
    ("MacBook Pro M4 Creator Laptop", "Technology", "High-performance laptop for design work, study sessions, editing, and presentations.", "1800.00", "Delhi", "Excellent", "catalog/photos/laptop.jpg"),
    ("Quechua Air Seconds Camping Tent", "Outdoors", "Premium two-person camping tent for quick escapes and weekend adventures.", "700.00", "Mysuru", "Good", "catalog/photos/tent.jpg"),
    ("DJI Mavic 3 Pro Drone", "Photography", "Advanced aerial camera drone for travel stories and outdoor production.", "2500.00", "Goa", "Like new", "catalog/photos/drone.jpg"),
    ("Analog Recording Studio Session", "Music", "A professionally treated control room with an analog console, studio monitors, and outboard gear for a full day of recording.", "2500.00", "Mumbai", "Excellent", "catalog/photos/lighting.jpg"),
    ("Breville Barista Espresso Machine", "Home", "Premium countertop espresso machine for events, pop-ups, and coffee lovers.", "1500.00", "Chandigarh", "Good", "catalog/photos/espresso.jpg"),
    ("Herman Miller-Style Office Chair", "Home", "Premium ergonomic chair for a focused home office or study setup.", "300.00", "Jaipur", "Like new", "catalog/photos/chair.jpg"),
]

DEMO_BOOKINGS = [
    # (product name, start offset in days from today, end offset, status)
    ("Canon EOS 6D Mark II Camera Kit", -46, -44, "returned"),
    ("Canon EOS 6D Mark II Camera Kit", -25, -22, "handed_over"),
    ("Canon EOS 6D Mark II Camera Kit", -15, -13, "approved"),
    ("Canon EOS 6D Mark II Camera Kit", -10, -8, "rejected"),
    ("Canon EOS 6D Mark II Camera Kit", 8, 11, "pending"),
    ("Quechua Air Seconds Camping Tent", 3, 6, "pending"),
    ("MacBook Pro M4 Creator Laptop", -8, -6, "approved"),
    ("Hybrid City Bicycle", -5, -2, "handed_over"),
    ("Full-HD Event Projector", -30, -27, "returned"),
    ("Skullcandy Premium Audio Bundle", -18, -16, "rejected"),
]

LEGACY_NAMES = {
    "Mirrorless Camera Kit": "Canon EOS 6D Mark II Camera Kit",
    "PlayStation 5 Bundle": "PlayStation 5 + GTA V Bundle",
    "Portable PA Speaker": "Skullcandy Premium Audio Bundle",
    "Acoustic Guitar": "Fender CD-60S Acoustic Guitar",
    "Fender American Ultra II Guitar": "Fender CD-60S Acoustic Guitar",
    "MacBook-Style Creator Laptop": "MacBook Pro M4 Creator Laptop",
    "Two-Person Camping Tent": "Quechua Air Seconds Camping Tent",
    "4K Travel Drone": "DJI Mavic 3 Pro Drone",
    "LED Video Light": "Analog Recording Studio Session",
    "Godox LED Video Light": "Analog Recording Studio Session",
    "Commercial Espresso Machine": "Breville Barista Espresso Machine",
    "Ergonomic Office Chair": "Herman Miller-Style Office Chair",
}

db = SessionLocal()
try:
    owner = db.scalar(select(User).where(User.email == "demo-owner@example.com"))
    if not owner:
        owner = User(email="demo-owner@example.com", password_hash=hash_password("password123"),
                     role="owner", full_name="Demo Owner")
        db.add(owner)
        db.flush()
        db.add(OwnerProfile(user_id=owner.id, location="Hyderabad", phone="+91 90000 00001",
                            bio="Sharing well-kept cameras, audio gear, and event equipment."))
    renter = db.scalar(select(User).where(User.email == "demo-renter@example.com"))
    if not renter:
        renter = User(email="demo-renter@example.com", password_hash=hash_password("password123"),
                      role="renter", full_name="Demo Renter")
        db.add(renter)
        db.flush()
        db.add(RenterProfile(user_id=renter.id, location="Hyderabad", phone="+91 90000 00002"))
    db.flush()
    for name, category, description, price, location, condition, image in PRODUCTS:
        product = db.scalar(select(Product).where(Product.name == name))
        if not product:
            old_names = [old for old, new in LEGACY_NAMES.items() if new == name]
            if name == "Canon EOS 6D Mark II Camera Kit":
                old_names.append("Demo Camera")
            if name == "PlayStation 5 + GTA V Bundle":
                old_names.append("Arcade Console")
            if name == "Hybrid City Bicycle":
                old_names.append("City Commuter Bike")
            if name == "Full-HD Event Projector":
                old_names.append("Cinema Projector")
            if name == "Skullcandy Premium Audio Bundle":
                old_names.append("Portable Sound System")
            product = next((db.scalar(select(Product).where(Product.name == old)) for old in old_names if db.scalar(select(Product).where(Product.name == old))), None)
            if product:
                product.name = name
        if product:
            product.category, product.description, product.daily_price = category, description, Decimal(price)
            product.pickup_location, product.condition, product.image_path = location, condition, image
            product.is_available, product.is_active = True, True
        else:
            db.add(Product(owner_id=owner.id, name=name, category=category, description=description,
                           daily_price=Decimal(price), pickup_location=location, condition=condition,
                           image_path=image, is_available=True, is_active=True))
    # Sessions disable autoflush, so flush new products before looking them up
    # for the demo bookings below (keeps a fresh-database seed to one run).
    db.flush()
    today = date.today()
    added_bookings = 0
    for product_name, start_offset, end_offset, status in DEMO_BOOKINGS:
        product = db.scalar(select(Product).where(Product.name == product_name))
        if not product:
            continue
        start = today + timedelta(days=start_offset)
        end = today + timedelta(days=end_offset)
        exists = db.scalar(select(Booking.id).where(
            Booking.product_id == product.id, Booking.renter_id == renter.id,
            Booking.start_date == start, Booking.end_date == end))
        if exists:
            continue
        days = (end - start).days
        db.add(Booking(product_id=product.id, renter_id=renter.id, start_date=start, end_date=end,
                       rental_days=days, total_price=product.daily_price * days, status=status))
        added_bookings += 1
    db.commit()
    print(f"Seeded {len(PRODUCTS)} RentIt products, demo owner/renter accounts, and {added_bookings} demo bookings.")
finally:
    db.close()
