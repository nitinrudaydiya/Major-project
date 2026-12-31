from datetime import date, datetime, timedelta
from decimal import Decimal
import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.security import hash_password
from backend.app.models import (
    Address,
    Booking,
    BookingItem,
    Category,
    CustomerProfile,
    Payment,
    ProviderDocument,
    ProviderProfile,
    Review,
    Service,
    ServiceImage,
    User,
)


CATEGORIES_SEED = [
    {
        "name": "AC repair and servicing",
        "slug": "ac-repair-and-servicing",
        "description": "Foam-jet AC servicing, gas refill, split/window installation, and cooling diagnostics.",
        "icon_class": "bi-snow2",
        "image_url": "/assets/images/cat-ac.jpg",
        "display_order": 1,
    },
    {
        "name": "Electrician",
        "slug": "electrician",
        "description": "Switchboard repair, ceiling fan mounting, MCB/inverter setup, and full wiring checks.",
        "icon_class": "bi-lightning-charge-fill",
        "image_url": "/assets/images/cat-electrician.jpg",
        "display_order": 2,
    },
    {
        "name": "Plumbing",
        "slug": "plumbing",
        "description": "Leak fixes, tap & mixer replacement, drain unblocking, and water tank fittings.",
        "icon_class": "bi-droplet-fill",
        "image_url": "/assets/images/cat-plumbing.jpg",
        "display_order": 3,
    },
    {
        "name": "Carpentry",
        "slug": "carpentry",
        "description": "Furniture assembly, door hinge alignment, lock installation, and custom woodwork.",
        "icon_class": "bi-hammer",
        "image_url": "/assets/images/cat-carpentry.jpg",
        "display_order": 4,
    },
    {
        "name": "Bathroom cleaning",
        "slug": "bathroom-cleaning",
        "description": "Deep descaling, tile scrubbing, sanitizing, and hard-water stain removal.",
        "icon_class": "bi-stars",
        "image_url": "/assets/images/cat-cleaning.jpg",
        "display_order": 5,
    },
    {
        "name": "Kitchen cleaning",
        "slug": "kitchen-cleaning",
        "description": "Chimney degreasing, cabinet wipe-down, stove & sink deep sanitization.",
        "icon_class": "bi-cup-hot-fill",
        "image_url": "/assets/images/cat-cleaning.jpg",
        "display_order": 6,
    },
    {
        "name": "Full home cleaning",
        "slug": "full-home-cleaning",
        "description": "End-to-end mechanized floor scrubbing, dusting, vacuuming, and room sanitization.",
        "icon_class": "bi-house-heart-fill",
        "image_url": "/assets/images/cat-cleaning.jpg",
        "display_order": 7,
    },
    {
        "name": "Sofa cleaning",
        "slug": "sofa-cleaning",
        "description": "Fabric & leather shampooing, vacuum extraction, stain & odor removal.",
        "icon_class": "bi-lamp-fill",
        "image_url": "/assets/images/cat-sofa.jpg",
        "display_order": 8,
    },
    {
        "name": "Pest control",
        "slug": "pest-control",
        "description": "Odorless gel & spray treatments for cockroaches, ants, termites, and bedbugs.",
        "icon_class": "bi-shield-check",
        "image_url": "/assets/images/cat-pest.jpg",
        "display_order": 9,
    },
    {
        "name": "Men's salon",
        "slug": "mens-salon",
        "description": "Precision haircuts, beard styling, de-tan facials, and relaxing head massage at home.",
        "icon_class": "bi-scissors",
        "image_url": "/assets/images/cat-salon.jpg",
        "display_order": 10,
    },
    {
        "name": "Women's salon",
        "slug": "womens-salon",
        "description": "Waxing, facials, manicure, pedicure, and hair styling by certified estheticians.",
        "icon_class": "bi-flower1",
        "image_url": "/assets/images/cat-salon.jpg",
        "display_order": 11,
    },
    {
        "name": "Massage and spa",
        "slug": "massage-and-spa",
        "description": "Aromatherapy, deep tissue, Swedish relaxation, and pain-relief therapy at home.",
        "icon_class": "bi-heart-pulse-fill",
        "image_url": "/assets/images/cat-spa.jpg",
        "display_order": 12,
    },
    {
        "name": "Appliance repair",
        "slug": "appliance-repair",
        "description": "Washing machine, refrigerator, microwave, RO purifier, and geyser repair.",
        "icon_class": "bi-tools",
        "image_url": "/assets/images/cat-appliance.jpg",
        "display_order": 13,
    },
    {
        "name": "Home painting",
        "slug": "home-painting",
        "description": "Interior room painting, waterproof exterior coats, texture walls, and putty finish.",
        "icon_class": "bi-paint-bucket",
        "image_url": "/assets/images/cat-painting.jpg",
        "display_order": 14,
    },
]


def _get_or_create_user(
    db: Session,
    email: str,
    full_name: str,
    phone: str,
    password: str,
    role: str,
) -> User:
    existing = db.scalar(select(User).where(User.email == email))
    if existing:
        return existing
    user = User(
        full_name=full_name,
        email=email,
        phone=phone,
        password_hash=hash_password(password),
        role=role,
        is_active=True,
    )
    db.add(user)
    db.flush()
    return user


def seed_initial_data(db: Session) -> dict[str, int]:
    """Idempotently seed categories, starter accounts, services, and sample reviews."""
    # 1. Categories (14 required categories)
    category_map: dict[str, Category] = {}
    created_categories = 0
    for item in CATEGORIES_SEED:
        cat = db.scalar(select(Category).where(Category.slug == item["slug"]))
        if not cat:
            cat = Category(**item, is_active=True)
            db.add(cat)
            db.flush()
            created_categories += 1
        category_map[item["slug"]] = cat

    # 2. Admin account
    _get_or_create_user(
        db,
        email="admin@localfix.com",
        full_name="LocalFix Operations Admin",
        phone="9000000001",
        password="Admin@123",
        role="admin",
    )

    # 3. Demo Customer account
    customer = _get_or_create_user(
        db,
        email="customer@localfix.com",
        full_name="Aarav Sharma",
        phone="9876543210",
        password="Customer@123",
        role="customer",
    )
    if not db.scalar(select(CustomerProfile).where(CustomerProfile.user_id == customer.id)):
        db.add(CustomerProfile(user_id=customer.id, preferred_city="Bengaluru"))
    customer_address = db.scalar(select(Address).where(Address.user_id == customer.id))
    if not customer_address:
        customer_address = Address(
            user_id=customer.id,
            label="Home",
            recipient_name="Aarav Sharma",
            phone="9876543210",
            street_line1="42, 12th Main Road, Indiranagar",
            street_line2="Near Metro Station",
            landmark="Opposite Maple Park",
            city="Bengaluru",
            state="Karnataka",
            postal_code="560038",
            is_default=True,
        )
        db.add(customer_address)
        db.flush()

    # 4. Approved Providers across trades
    providers_spec = [
        (
            "cooltech@localfix.com",
            "Vikram Nair",
            "9811112201",
            "CoolTech Climate & Appliance Pros",
            "Certified HVAC and home appliance specialists with 8+ years of residential experience.",
            8,
            "Bengaluru",
            "Indiranagar, Koramangala, HSR",
            "ac_tech",
        ),
        (
            "sparkflow@localfix.com",
            "Rohan Kulkarni",
            "9811112202",
            "SparkFlow Electrical & Plumbing",
            "Licensed electricians, plumbers, and precision carpenters for modern apartments.",
            7,
            "Bengaluru",
            "Whitefield, Marathahalli, Bellandur",
            "home_trades",
        ),
        (
            "purenest@localfix.com",
            "Meera Deshmukh",
            "9811112203",
            "PureNest Deep Clean & Shield",
            "Eco-safe home sanitization, upholstery spa, pest shield, and interior wall finishing.",
            6,
            "Bengaluru",
            "All Bengaluru Zones",
            "clean_paint",
        ),
        (
            "velvetglow@localfix.com",
            "Ananya Kapoor",
            "9811112204",
            "VelvetGlow Salon & Wellness Studio",
            "Hygiene-first at-home grooming, salon care, and certified therapeutic spa sessions.",
            5,
            "Bengaluru",
            "Central, East & South Bengaluru",
            "salon_spa",
        ),
    ]

    provider_map: dict[str, ProviderProfile] = {}
    for email, name, phone, biz, bio, exp, city, area, key in providers_spec:
        u = _get_or_create_user(db, email, name, phone, "Provider@123", "provider")
        prof = db.scalar(select(ProviderProfile).where(ProviderProfile.user_id == u.id))
        if not prof:
            prof = ProviderProfile(
                user_id=u.id,
                business_name=biz,
                bio=bio,
                experience_years=exp,
                city=city,
                service_area=area,
                approval_status="approved",
                average_rating=Decimal("4.85"),
                total_reviews=12,
                is_available=True,
            )
            db.add(prof)
            db.flush()
            db.add(
                ProviderDocument(
                    provider_id=prof.id,
                    document_type="id_proof",
                    document_number=f"LF-VER-{prof.id:04d}",
                    file_url="/assets/images/cat-ac.jpg",
                    verification_status="verified",
                    reviewed_at=datetime.utcnow(),
                )
            )
        provider_map[key] = prof

    # 5. Services across all 14 categories
    services_seed = [
        ("ac-repair-and-servicing", "ac_tech", "PowerJet Split AC Service", "powerjet-split-ac-service", "Foam-jet indoor & outdoor unit deep cleaning with 30-day warranty.", "Complete 10-point AC inspection, anti-bacterial foam-jet coil wash, drain line flushing, and cooling pressure check.", 599, 499, 60, "/assets/images/cat-ac.jpg"),
        ("ac-repair-and-servicing", "ac_tech", "AC Gas Refill & Leak Check", "ac-gas-refill-leak-check", "Nitrogen leak testing and complete refrigerant top-up.", "Full pressure check, brazing if minor leak detected, vacuuming, and R32/R410A refrigerant refill.", 2499, 2199, 90, "/assets/images/cat-ac.jpg"),
        ("electrician", "home_trades", "Switchboard & Socket Repair", "switchboard-socket-repair", "Safe replacement of burnt sockets, regulators, and modular plates.", "Certified technician fixes faulty switches, loose wiring, or modular sockets with genuine ISI-grade checks.", 249, 199, 45, "/assets/images/cat-electrician.jpg"),
        ("electrician", "home_trades", "Ceiling Fan Installation & Balancing", "ceiling-fan-installation", "Precision mounting, capacitor replacement, and wobble check.", "Standard or BLDC ceiling fan installation, regulator connection, and noise-free balancing test.", 399, 349, 45, "/assets/images/cat-electrician.jpg"),
        ("plumbing", "home_trades", "Tap & Mixer Repair or Replacement", "tap-mixer-repair", "Stop dripping taps or install modern bathroom mixers.", "Includes washer/spindle change or new wall/basin mixer mounting with Teflon sealing and leak test.", 299, 249, 45, "/assets/images/cat-plumbing.jpg"),
        ("plumbing", "home_trades", "Blocked Drain & Sink Unclogging", "blocked-drain-unclogging", "High-pressure snake & trap cleaning for kitchen or bath drains.", "Clears grease, hair, and stubborn clogs without damaging PVC or brass traps.", 449, 399, 60, "/assets/images/cat-plumbing.jpg"),
        ("carpentry", "home_trades", "Door Hinge, Lock & Latch Fix", "door-hinge-lock-fix", "Alignment for sagging doors and smart/mortise lock fitting.", "Precision planing, screw reinforcement, and smooth latch/deadbolt installation.", 399, 349, 60, "/assets/images/cat-carpentry.jpg"),
        ("carpentry", "home_trades", "Flat-Pack Furniture Assembly", "furniture-assembly", "Wardrobe, study desk, or bed assembly with power tools.", "Accurate leveling, wall-anchoring check, and hardware tightening for modular furniture.", 699, 599, 90, "/assets/images/cat-carpentry.jpg"),
        ("bathroom-cleaning", "clean_paint", "Intense Bathroom Deep Cleaning", "intense-bathroom-deep-cleaning", "Descaling of tiles, glass partitions, taps, and commode.", "Removes hard-water rings, soap scum, and grout grime using hospital-grade non-acidic cleaners.", 549, 449, 75, "/assets/images/cat-cleaning.jpg"),
        ("bathroom-cleaning", "clean_paint", "Move-In 2-Bathroom Sanitization Pack", "move-in-2-bathroom-pack", "Complete deep clean for 2 bathrooms including exhaust fan.", "Covers ceiling cobwebs, tile scrubbing, mirror polishing, chrome shine, and drain deodorizing.", 999, 849, 130, "/assets/images/cat-cleaning.jpg"),
        ("kitchen-cleaning", "clean_paint", "Chimney & Hob Deep Degreasing", "chimney-hob-deep-degreasing", "Oil-sludge removal from baffle filters, blower, and stove.", "Restores suction power and eliminates sticky grease buildup across chimney hood and gas burners.", 799, 649, 90, "/assets/images/cat-cleaning.jpg"),
        ("kitchen-cleaning", "clean_paint", "Complete Kitchen Scrub & Sanitize", "complete-kitchen-scrub", "Cabinet fronts, countertops, sink, backsplash, and floor.", "Thorough grease-cutting wipe-down and sanitization for hygienic daily cooking.", 1199, 999, 120, "/assets/images/cat-cleaning.jpg"),
        ("full-home-cleaning", "clean_paint", "2 BHK Full Home Deep Cleaning", "2-bhk-full-home-deep-cleaning", "Mechanized floor scrubbing, dusting, kitchen & bathrooms.", "4-member trained crew with single-disc floor scrubber, HEPA vacuum, and eco-safe disinfectants.", 3999, 3499, 240, "/assets/images/cat-cleaning.jpg"),
        ("full-home-cleaning", "clean_paint", "3 BHK Furnished Home Deep Clean", "3-bhk-furnished-deep-clean", "Top-to-bottom cleaning for living, 3 bedrooms, kitchen & baths.", "Includes balcony wash, window tracks, fan blades, upholstery vacuuming, and deep bath descaling.", 4999, 4399, 300, "/assets/images/cat-cleaning.jpg"),
        ("sofa-cleaning", "clean_paint", "5-Seater Fabric Sofa Shampooing", "5-seater-sofa-shampooing", "Dry vacuuming, foam shampoo scrub, and wet extraction.", "Lifts embedded dust mites, coffee/food stains, and odors while drying fast.", 799, 649, 75, "/assets/images/cat-sofa.jpg"),
        ("sofa-cleaning", "clean_paint", "Mattress & Carpet Deep Extraction", "mattress-carpet-extraction", "UV vacuum sanitization and deep fabric stain treatment.", "Ideal for allergy-prone homes; removes dust allergens and refreshes king/queen mattresses.", 899, 749, 75, "/assets/images/cat-sofa.jpg"),
        ("pest-control", "clean_paint", "Cockroach & Ant Gel Control", "cockroach-ant-gel-control", "Odorless kitchen-safe gel baiting + crack spray treatment.", "No need to empty utensils; targets nesting colonies with 90-day service warranty.", 999, 849, 60, "/assets/images/cat-pest.jpg"),
        ("pest-control", "clean_paint", "Complete Home Termite & Bedbug Shield", "termite-bedbug-shield", "Targeted perimeter barrier & dual-visit bedbug eradication.", "Safe WHO-approved formulations applied by certified pest technicians.", 2199, 1899, 120, "/assets/images/cat-pest.jpg"),
        ("mens-salon", "salon_spa", "Haircut, Beard Grooming & Head Massage", "mens-haircut-beard-massage", "Mess-free home grooming with disposable capes & sterilized tools.", "Tailored haircut, sharp beard trim, and 15-minute relaxing oil head massage.", 499, 399, 50, "/assets/images/cat-salon.jpg"),
        ("mens-salon", "salon_spa", "Men's Charcoal De-Tan & Cleanup", "mens-charcoal-detan-cleanup", "Deep pore cleansing, blackhead removal, and cooling mask.", "Revitalizes sun-exposed skin with single-use sachets and clean hygiene kit.", 699, 599, 45, "/assets/images/cat-salon.jpg"),
        ("womens-salon", "salon_spa", "Signature Roll-On Waxing & Threading", "womens-rollon-waxing", "Hygienic chocolate/rica roll-on wax for full arms & legs.", "Single-use cartridges and soothing post-wax aloe gel for smooth, bump-free skin.", 999, 849, 70, "/assets/images/cat-salon.jpg"),
        ("womens-salon", "salon_spa", "Radiance Gold Facial & Spa Pedicure", "womens-radiance-facial-pedicure", "6-step brightening facial paired with relaxing foot spa.", "Includes exfoliation, lymphatic massage, sheet mask, and cuticle/heel care.", 1599, 1349, 100, "/assets/images/cat-salon.jpg"),
        ("massage-and-spa", "salon_spa", "60-Min Swedish Stress-Relief Massage", "swedish-stress-relief-massage", "Full-body relaxation therapy with warm essential oils.", "Portable spa table, fresh disposable linens, and calming aromatherapy at your doorstep.", 1499, 1249, 60, "/assets/images/cat-spa.jpg"),
        ("massage-and-spa", "salon_spa", "Deep Tissue Neck, Back & Shoulder Therapy", "deep-tissue-therapy", "Targeted knot release for desk fatigue and muscle stiffness.", "Performed by certified therapists using therapeutic pressure techniques.", 1699, 1399, 75, "/assets/images/cat-spa.jpg"),
        ("appliance-repair", "ac_tech", "Washing Machine Checkup & Repair", "washing-machine-repair", "Front-load & top-load spin, drain, and PCB diagnostics.", "Covers drum noise, water inlet valve, drain pump, and error code troubleshooting.", 349, 299, 60, "/assets/images/cat-appliance.jpg"),
        ("appliance-repair", "ac_tech", "Refrigerator Cooling & Compressor Fix", "refrigerator-cooling-repair", "Single/double-door cooling diagnostics and thermostat fix.", "Solves low cooling, frost buildup, relay overload, and door gasket issues.", 399, 349, 60, "/assets/images/cat-appliance.jpg"),
        ("home-painting", "clean_paint", "Single Accent Wall Texture & Paint", "accent-wall-painting", "2-coat Asian/Dulux washable emulsion or designer texture.", "Includes furniture masking, crack putty filling, primer, and spotless post-paint cleanup.", 2499, 2199, 240, "/assets/images/cat-painting.jpg"),
        ("home-painting", "clean_paint", "1 BHK Full Interior Refresh Painting", "1-bhk-interior-painting", "Low-VOC washable matte finish for living, bedroom & kitchen.", "Laser-measured quote, dust-free sanding, and on-time completion guarantee.", 8999, 7999, 480, "/assets/images/cat-painting.jpg"),
    ]

    created_services = 0
    seeded_services: list[Service] = []
    for cat_slug, prov_key, title, slug, short_desc, full_desc, price, disc, dur, img_url in services_seed:
        svc = db.scalar(select(Service).where(Service.slug == slug))
        if not svc:
            svc = Service(
                category_id=category_map[cat_slug].id,
                provider_id=provider_map[prov_key].id,
                title=title,
                slug=slug,
                short_description=short_desc,
                description=full_desc,
                price=Decimal(str(price)),
                discount_price=Decimal(str(disc)) if disc else None,
                duration_minutes=dur,
                average_rating=Decimal("4.85"),
                total_reviews=1,
                is_active=True,
            )
            db.add(svc)
            db.flush()
            db.add(
                ServiceImage(
                    service_id=svc.id,
                    image_url=img_url,
                    alt_text=title,
                    is_primary=True,
                    sort_order=0,
                )
            )
            created_services += 1
        seeded_services.append(svc)

    # 6. Sample completed booking + verified review so testimonials/ratings are live from MySQL
    existing_booking = db.scalar(select(Booking).where(Booking.booking_code == "LF-DEMO-1001"))
    if not existing_booking and seeded_services:
        first_svc = seeded_services[0]
        amt = first_svc.discount_price or first_svc.price
        demo_booking = Booking(
            booking_code="LF-DEMO-1001",
            customer_id=customer.id,
            provider_id=first_svc.provider_id,
            address_id=customer_address.id,
            scheduled_date=date.today() - timedelta(days=3),
            scheduled_time_slot="10:00 AM - 11:00 AM",
            status="completed",
            subtotal_amount=amt,
            discount_amount=Decimal("0.00"),
            tax_amount=Decimal("0.00"),
            total_amount=amt,
            customer_notes="Please call on arrival.",
        )
        db.add(demo_booking)
        db.flush()
        db.add(
            BookingItem(
                booking_id=demo_booking.id,
                service_id=first_svc.id,
                service_title_snapshot=first_svc.title,
                unit_price=amt,
                quantity=1,
                line_total=amt,
            )
        )
        db.add(
            Payment(
                booking_id=demo_booking.id,
                payment_method="online_test",
                payment_status="paid",
                amount=amt,
                transaction_reference=f"TXN-{secrets.token_hex(6).upper()}",
                gateway_name="localfix_test_pay",
                gateway_response_json={"mode": "test", "status": "captured"},
                paid_at=datetime.utcnow() - timedelta(days=3),
            )
        )
        db.add(
            Review(
                booking_id=demo_booking.id,
                service_id=first_svc.id,
                customer_id=customer.id,
                provider_id=first_svc.provider_id,
                rating=5,
                comment="Punctual technician, super clean foam-jet wash, and cooling improved immediately!",
                is_visible=True,
            )
        )

    db.commit()
    return {
        "categories_created": created_categories,
        "services_created": created_services,
        "total_categories": len(category_map),
        "total_services": len(seeded_services),
    }
