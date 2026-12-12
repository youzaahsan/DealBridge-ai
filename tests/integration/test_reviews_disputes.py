from fastapi.testclient import TestClient

def test_review_eligibility_and_dispute_resolution(
    client: TestClient,
    seller_headers: dict,
    buyer_headers: dict,
    admin_headers: dict
):
    # Setup order
    p = client.post("/products", json={
        "title": "Kindle Paperwhite 11th Gen",
        "category_id": 3,
        "price": 38000.00,
        "stock": 2,
        "condition": "new",
        "description": "E-reader"
    }, headers=seller_headers).json()

    r = client.post("/buyer-requests", json={
        "original_request": "Kindle Paperwhite",
        "max_budget": 40000.00
    }, headers=buyer_headers).json()

    off = client.post("/offers", json={
        "buyer_request_id": r["id"],
        "product_id": p["id"],
        "offered_price": 37000.00
    }, headers=seller_headers).json()

    deal = client.post(f"/offers/{off['id']}/accept", headers=buyer_headers).json()
    order = client.post("/orders", json={
        "deal_id": deal["id"],
        "shipping_address": "DHA Phase 5, Karachi"
    }, headers=buyer_headers).json()
    order_id = order["id"]

    # 1. Attempt review while order is still 'pending' -> MUST FAIL
    rev_fail = client.post("/reviews", json={
        "order_id": order_id,
        "rating": 5,
        "comment": "Fast service"
    }, headers=buyer_headers)
    assert rev_fail.status_code == 400
    assert "delivered" in rev_fail.json()["detail"].lower()

    # 2. Progress order to delivered
    client.patch(f"/orders/{order_id}/status", json={"status": "confirmed"}, headers=seller_headers)
    client.patch(f"/orders/{order_id}/status", json={"status": "processing"}, headers=seller_headers)
    client.patch(f"/orders/{order_id}/status", json={"status": "shipped"}, headers=seller_headers)
    client.patch(f"/orders/{order_id}/status", json={"status": "delivered"}, headers=seller_headers)

    # 3. Submit review now -> MUST SUCCEED
    rev_ok = client.post("/reviews", json={
        "order_id": order_id,
        "rating": 5,
        "comment": "Excellent packaging and device exactly as described!"
    }, headers=buyer_headers)
    assert rev_ok.status_code == 201
    assert rev_ok.json()["rating"] == 5

    # 4. Duplicate review on same order -> MUST FAIL (409 Conflict)
    rev_dup = client.post("/reviews", json={
        "order_id": order_id,
        "rating": 5,
        "comment": "Trying to review again"
    }, headers=buyer_headers)
    assert rev_dup.status_code == 409

    # 5. Open dispute
    disp_res = client.post("/disputes", json={
        "order_id": order_id,
        "reason": "Damaged outer box",
        "description": "Outer packaging was dented during courier handling."
    }, headers=buyer_headers)
    assert disp_res.status_code == 201
    disp_id = disp_res.json()["id"]

    # 6. Admin resolves dispute
    res_admin = client.patch(f"/disputes/{disp_id}/resolve", json={
        "status": "resolved_buyer",
        "resolution": "Partial discount coupon issued to buyer for courier box damage."
    }, headers=admin_headers)
    assert res_admin.status_code == 200
    assert res_admin.json()["status"] == "resolved_buyer"
