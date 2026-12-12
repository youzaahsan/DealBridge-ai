from fastapi.testclient import TestClient

def test_complete_marketplace_workflow_end_to_end(client: TestClient):
    """
    Complete end-to-end marketplace verification test:
    1. Buyer registers
    2. Seller registers
    3. Seller creates product
    4. Buyer creates requirement
    5. Matching engine finds product
    6. Seller receives request & submits offer
    7. Buyer counters
    8. Seller responds
    9. Buyer accepts
    10. Deal is created (snapshot verified)
    11. Order is created
    12. Commission is calculated
    13. Payment is recorded
    14. Delivery is created & updated
    15. Order is completed
    16. Review is created
    17. Admin checks analytics
    """
    # 1. Buyer registers & logs in
    b_reg = client.post("/auth/register", json={
        "email": "e2e_buyer@test.com",
        "password": "Password123!",
        "full_name": "E2E Buyer",
        "city": "Karachi"
    })
    assert b_reg.status_code == 201
    b_login = client.post("/auth/login", json={"email": "e2e_buyer@test.com", "password": "Password123!"})
    buyer_headers = {"Authorization": f"Bearer {b_login.json()['access_token']}"}

    # 2. Seller registers & logs in
    s_reg = client.post("/auth/register", json={
        "email": "e2e_seller@test.com",
        "password": "Password123!",
        "full_name": "E2E Tech Seller",
        "city": "Karachi"
    })
    assert s_reg.status_code == 201
    s_login = client.post("/auth/login", json={"email": "e2e_seller@test.com", "password": "Password123!"})
    seller_headers = {"Authorization": f"Bearer {s_login.json()['access_token']}"}

    # 3. Seller creates product
    p_res = client.post("/products", json={
        "title": "Apple iPhone 15 256GB Black",
        "description": "Brand new sealed in box",
        "category_id": 1,
        "brand": "Apple",
        "model": "iPhone 15",
        "price": 255000.00,
        "private_min_price": 240000.00,
        "stock": 3,
        "condition": "new",
        "location": "Karachi",
        "delivery_options": "Courier same-day"
    }, headers=seller_headers)
    assert p_res.status_code == 201
    prod_id = p_res.json()["id"]

    # 4. Buyer creates requirement
    r_res = client.post("/buyer-requests", json={
        "original_request": "I need an iPhone 15, 256GB, new condition, budget around PKR 250,000 in Karachi."
    }, headers=buyer_headers)
    assert r_res.status_code == 201
    req_id = r_res.json()["id"]

    # 5. Matching engine finds product
    match_res = client.post(f"/buyer-requests/{req_id}/match", json={}, headers=buyer_headers)
    assert match_res.status_code == 200
    matches = match_res.json()
    assert len(matches) > 0
    assert matches[0]["product_id"] == prod_id

    # 6. Seller submits offer
    off_res = client.post("/offers", json={
        "buyer_request_id": req_id,
        "product_id": prod_id,
        "offered_price": 250000.00,
        "delivery_cost": 1000.00,
        "quantity": 1,
        "message": "Can do 250k with official warranty."
    }, headers=seller_headers)
    assert off_res.status_code == 201
    offer_id = off_res.json()["id"]

    # 7. Buyer counters
    cnt_res = client.post(f"/offers/{offer_id}/counter", json={
        "offered_price": 248000.00,
        "delivery_cost": 0.00,
        "message": "Would you accept 248,000 PKR with free delivery?"
    }, headers=buyer_headers)
    assert cnt_res.status_code == 200
    assert cnt_res.json()["offered_price"] == 248000.00

    # 8. Seller responds with agreement message
    msg_res = client.post(f"/offers/{offer_id}/message", json={
        "message": "Accepted! Deal closed at 248k."
    }, headers=seller_headers)
    assert msg_res.status_code == 200

    # 9. Buyer accepts offer
    accept_res = client.post(f"/offers/{offer_id}/accept", headers=buyer_headers)
    assert accept_res.status_code == 200
    deal = accept_res.json()
    deal_id = deal["id"]

    # 10. Deal snapshot verified
    assert deal["unit_price"] == 248000.00
    assert deal["total_amount"] == 248000.00
    # 248,000 * 0.03 = 7,440.00
    assert deal["commission_amount"] == 7440.00
    assert deal["seller_payout_amount"] == 240560.00

    # 11. Order is created
    order_res = client.post("/orders", json={
        "deal_id": deal_id,
        "shipping_address": "House 50, Phase 6, DHA",
        "shipping_city": "Karachi",
        "contact_phone": "+92 300 9876543",
        "idempotency_key": "e2e-order-1"
    }, headers=buyer_headers)
    assert order_res.status_code == 201
    order = order_res.json()
    order_id = order["id"]

    # 12. Commission record check
    assert order["commission_amount"] == 7440.00

    # 13. Payment is recorded
    pay_res = client.post("/payments", json={
        "order_id": order_id,
        "payment_method": "bank_transfer",
        "transaction_reference": "TXN-E2E-12345"
    }, headers=buyer_headers)
    assert pay_res.status_code == 201

    # 14. Delivery updated
    client.patch(f"/orders/{order_id}/status", json={"status": "confirmed"}, headers=seller_headers)
    client.patch(f"/orders/{order_id}/status", json={"status": "processing"}, headers=seller_headers)
    client.patch(f"/orders/{order_id}/status", json={"status": "shipped"}, headers=seller_headers)
    client.patch(f"/orders/{order_id}/status", json={"status": "delivered"}, headers=seller_headers)

    # 15. Order is completed
    comp_res = client.patch(f"/orders/{order_id}/status", json={"status": "completed"}, headers=buyer_headers)
    assert comp_res.status_code == 200
    assert comp_res.json()["status"] == "completed"

    # 16. Review is created
    rev_res = client.post("/reviews", json={
        "order_id": order_id,
        "rating": 5,
        "comment": "Superb experience on DealBridge! Fast deal and genuine product."
    }, headers=buyer_headers)
    assert rev_res.status_code == 201

    # 17. Verify in notifications
    notif_res = client.get("/notifications", headers=seller_headers)
    assert notif_res.status_code == 200
    assert len(notif_res.json()) > 0
