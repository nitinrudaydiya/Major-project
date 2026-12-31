from datetime import date, timedelta
from tests.conftest import auth_headers


def test_checkout_test_payment_and_cancel_flow(client):
    headers = auth_headers(client, "customer@localfix.com", "Customer@123")

    # Create a new address
    addr_resp = client.post(
        "/api/v1/customer/addresses",
        headers=headers,
        json={
            "label": "Work",
            "recipient_name": "Aarav Sharma",
            "phone": "9876543210",
            "street_line1": "88 MG Road",
            "city": "Bengaluru",
            "state": "Karnataka",
            "postal_code": "560001",
            "is_default": False,
        },
    )
    assert addr_resp.status_code == 201
    address_id = addr_resp.json()["id"]

    svcs = client.get("/api/v1/services?page_size=2").json()["items"]
    svc_id = svcs[0]["id"]

    # Checkout online_test
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    chk = client.post(
        "/api/v1/customer/checkout",
        headers=headers,
        json={
            "address_id": address_id,
            "scheduled_date": tomorrow,
            "scheduled_time_slot": "11:00 AM - 12:30 PM",
            "payment_method": "online_test",
            "items": [{"service_id": svc_id, "quantity": 1}],
        },
    )
    assert chk.status_code == 201, chk.text
    bookings = chk.json()
    assert len(bookings) == 1
    booking_id = bookings[0]["id"]
    assert bookings[0]["payment"]["payment_status"] == "pending"

    # Verify payment success
    verify = client.post(
        "/api/v1/payments/test/verify",
        headers=headers,
        json={
            "booking_ids": [booking_id],
            "simulate_outcome": "success",
            "payment_channel": "test_card",
            "last4": "4242",
        },
    )
    assert verify.status_code == 200
    assert verify.json()[0]["payment"]["payment_status"] == "paid"

    # Cancel booking -> payment refunded
    cancel = client.post(
        f"/api/v1/customer/bookings/{booking_id}/cancel",
        headers=headers,
        json={"reason": "Plan changed"},
    )
    assert cancel.status_code == 200
    assert cancel.json()["status"] == "cancelled"
    assert cancel.json()["payment"]["payment_status"] == "refunded"

    # Customer cannot access admin stats (RBAC)
    rbac = client.get("/api/v1/admin/stats", headers=headers)
    assert rbac.status_code == 403
