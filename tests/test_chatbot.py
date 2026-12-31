from tests.conftest import auth_headers


def test_chatbot_catalog_grounding_and_booking_lookup(client):
    sug = client.get("/api/v1/chatbot/suggestions")
    assert sug.status_code == 200
    assert len(sug.json()["questions"]) >= 3

    # Guest price lookup
    guest_msg = client.post(
        "/api/v1/chatbot/message",
        json={"message": "What is the price of AC servicing?"},
    )
    assert guest_msg.status_code == 200, guest_msg.text
    body = guest_msg.json()
    session_uuid = body["session_uuid"]
    assert "AC" in body["assistant_message"]["message_text"]

    # Authenticated booking status lookup reusing session
    cust_headers = auth_headers(client, "customer@localfix.com", "Customer@123")
    auth_msg = client.post(
        "/api/v1/chatbot/message",
        headers=cust_headers,
        json={"session_uuid": session_uuid, "message": "What is my latest booking status?"},
    )
    assert auth_msg.status_code == 200
    assert "LF-" in auth_msg.json()["assistant_message"]["message_text"]

    # History persisted in database
    hist = client.get(f"/api/v1/chatbot/sessions/{session_uuid}", headers=cust_headers)
    assert hist.status_code == 200
    assert len(hist.json()["messages"]) >= 5
