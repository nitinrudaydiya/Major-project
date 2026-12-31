from datetime import date, timedelta
from tests.conftest import auth_headers


def test_provider_approval_job_lifecycle_review_and_complaint(client):
    # 1. Register new provider
    prov_reg = client.post(
        "/api/v1/auth/register/provider",
        json={
            "full_name": "Kiran Verma",
            "email": "kiran.pro@localfix.com",
            "phone": "9988776655",
            "password": "Provider@123",
            "business_name": "Kiran Smart Fixers",
            "experience_years": 5,
            "city": "Bengaluru",
        },
    )
    assert prov_reg.status_code == 201
    prov_headers = {"Authorization": f"Bearer {prov_reg.json()['access_token']}"}

    # Upload document while pending
    doc_resp = client.post(
        "/api/v1/provider/documents",
        headers=prov_headers,
        data={"document_type": "id_proof", "document_number": "ID-9988"},
        files={"file": ("id_card.png", b"fake-png-bytes", "image/png")},
    )
    assert doc_resp.status_code == 201, doc_resp.text

    cats = client.get("/api/v1/categories").json()
    elec_cat = next(c for c in cats if c["slug"] == "electrician")

    # Blocked from adding service until approved
    blocked_svc = client.post(
        "/api/v1/provider/services",
        headers=prov_headers,
        json={
            "category_id": elec_cat["id"],
            "title": "Smart MCB Panel Setup",
            "short_description": "Complete MCB box diagnostics and replacement.",
            "description": "Includes breaker load testing and proper earthing check.",
            "price": 799,
            "duration_minutes": 60,
        },
    )
    assert blocked_svc.status_code == 403

    # 2. Admin approves provider
    admin_headers = auth_headers(client, "admin@localfix.com", "Admin@123")
    providers = client.get("/api/v1/admin/providers?status=pending", headers=admin_headers).json()
    kiran = next(p for p in providers if p["business_name"] == "Kiran Smart Fixers")

    approve = client.patch(
        f"/api/v1/admin/providers/{kiran['id']}/approval",
        headers=admin_headers,
        json={"approval_status": "approved"},
    )
    assert approve.status_code == 200
    assert approve.json()["approval_status"] == "approved"

    # 3. Approved provider adds service
    svc_resp = client.post(
        "/api/v1/provider/services",
        headers=prov_headers,
        json={
            "category_id": elec_cat["id"],
            "title": "Smart MCB Panel Setup",
            "short_description": "Complete MCB box diagnostics and replacement.",
            "description": "Includes breaker load testing and proper earthing check.",
            "price": 799,
            "duration_minutes": 60,
        },
    )
    assert svc_resp.status_code == 201, svc_resp.text
    new_svc_id = svc_resp.json()["id"]

    # 4. Customer books with COD
    cust_headers = auth_headers(client, "customer@localfix.com", "Customer@123")
    addrs = client.get("/api/v1/customer/addresses", headers=cust_headers).json()
    booking = client.post(
        "/api/v1/customer/checkout",
        headers=cust_headers,
        json={
            "address_id": addrs[0]["id"],
            "scheduled_date": date.today().isoformat(),
            "scheduled_time_slot": "04:30 PM - 06:00 PM",
            "payment_method": "cod",
            "items": [{"service_id": new_svc_id, "quantity": 1}],
        },
    ).json()[0]
    bid = booking["id"]

    # 5. Provider accepts -> starts -> completes (COD auto marked paid)
    for st in ("accepted", "in_progress", "completed"):
        up = client.patch(
            f"/api/v1/provider/bookings/{bid}/status",
            headers=prov_headers,
            json={"status": st},
        )
        assert up.status_code == 200, up.text
    assert up.json()["payment"]["payment_status"] == "paid"

    # 6. Customer submits review & complaint; admin resolves complaint & checks stats
    rev = client.post(
        "/api/v1/customer/reviews",
        headers=cust_headers,
        json={"booking_id": bid, "rating": 5, "comment": "Super clean MCB wiring!"},
    )
    assert rev.status_code == 201

    comp = client.post(
        "/api/v1/customer/complaints",
        headers=cust_headers,
        json={
            "booking_id": bid,
            "subject": "Invoice copy needed",
            "description": "Please share a GST copy for this completed service.",
        },
    )
    assert comp.status_code == 201
    comp_id = comp.json()["id"]

    res_comp = client.patch(
        f"/api/v1/admin/complaints/{comp_id}",
        headers=admin_headers,
        json={"status": "resolved", "admin_resolution_notes": "Invoice sent via email."},
    )
    assert res_comp.status_code == 200
    assert res_comp.json()["status"] == "resolved"

    stats = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert stats.status_code == 200
    assert stats.json()["total_bookings"] >= 2
    assert float(stats.json()["paid_revenue"]) > 0
