EXPECTED_CATEGORIES = {
    "AC repair and servicing",
    "Electrician",
    "Plumbing",
    "Carpentry",
    "Bathroom cleaning",
    "Kitchen cleaning",
    "Full home cleaning",
    "Sofa cleaning",
    "Pest control",
    "Men's salon",
    "Women's salon",
    "Massage and spa",
    "Appliance repair",
    "Home painting",
}


def test_dynamic_categories_and_service_search(client):
    cats_resp = client.get("/api/v1/categories")
    assert cats_resp.status_code == 200
    cats = cats_resp.json()
    names = {c["name"] for c in cats}
    assert EXPECTED_CATEGORIES.issubset(names)

    svc_resp = client.get("/api/v1/services?q=AC&sort_by=price_asc")
    assert svc_resp.status_code == 200
    svcs = svc_resp.json()
    assert svcs["total"] >= 1
    first_id = svcs["items"][0]["id"]

    detail = client.get(f"/api/v1/services/{first_id}")
    assert detail.status_code == 200
    assert detail.json()["id"] == first_id

    revs = client.get(f"/api/v1/services/{first_id}/reviews")
    assert revs.status_code == 200
