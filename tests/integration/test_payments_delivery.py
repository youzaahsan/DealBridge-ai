from fastapi.testclient import TestClient

def test_payments_and_delivery_lifecycle(
    client: TestClient,
    seller_headers: dict,
    buyer_headers: dict
):
    # Setup deal and order
    p = client.post("/products", json={
        "title": "Logitech MX Master 3S",
        "category_id": 8,
        "price": 28000.00,
        "stock": 5,
        "condition": "new",
        "description": "Ergonomic wireless mouse"
    }, headers=seller_headers).json()

    r = client.post("/buyer-requests", json={
        "original_request": "Need Logitech MX Master 3S mouse",
        "max_budget": 28000.00
    }, headers=buyer_headers).json()

    off = client.post("/offers", json={
        "buyer_request_id": r["id"],
        "product_id": p["id"],
        "offered_price": 27000.00,
        "delivery_cost": 500.00,
        "quantity": 1
    }, headers=seller_headers).json()

    deal = client.post(f"/offers/{off['id']}/accept", headers=buyer_headers).json()
    order = client.post("/orders", json={
        "deal_id": deal["id"],
        "shipping_address": "Main Blvd, Gulberg",
        "shipping_city": "Lahore",
        "contact_phone": "+92 321 0000000"
    }, headers=buyer_headers).json()
    order_id = order["id"]

    # 1. Record Cash on Delivery payment
    pay_res = client.post("/payments", json={
        "order_id": order_id,
        "payment_method": "cod"
    }, headers=buyer_headers)
    assert pay_res.status_code == 201
    pay_data = pay_res.json()
    assert pay_data["amount"] == 27500.00
    assert pay_data["payment_method"] == "cod"

    # 2. Update delivery tracking as seller
    # Fetch order to get delivery_id
    ord_details = client.get(f"/orders/{order_id}", headers=buyer_headers).json()
    # Find delivery from database via patch
    del_res = client.patch("/delivery/1", json={
        "tracking_number": "TCS-998877",
        "courier_name": "TCS Express",
        "status": "in_transit"
    }, headers=seller_headers)
    assert del_res.status_code == 200
    assert del_res.json()["tracking_number"] == "TCS-998877"

    # 3. Webhook simulation with valid mock signature
    webhook_payload = {
        "event_type": "charge.succeeded",
        "order_id": order_id,
        "amount": 27500.00,
        "currency": "PKR",
        "signature": "mock-valid-sig",
        "idempotency_key": "wh-logi-1"
    }
    wh_res = client.post("/payments/webhook", json=webhook_payload)
    assert wh_res.status_code == 200
    assert wh_res.json()["status"] == "completed"
