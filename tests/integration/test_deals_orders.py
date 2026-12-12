from fastapi.testclient import TestClient

def test_deal_creation_snapshot_and_order_lifecycle(
    client: TestClient,
    seller_headers: dict,
    buyer_headers: dict
):
    # Setup
    p_res = client.post("/products", json={
        "title": "Dell XPS 15 9530 Laptop",
        "description": "Core i7, 32GB RAM, 1TB SSD",
        "category_id": 2,
        "price": 300000.00,
        "stock": 2,
        "condition": "new"
    }, headers=seller_headers)
    prod_id = p_res.json()["id"]

    r_res = client.post("/buyer-requests", json={
        "original_request": "Need Dell XPS 15 laptop under 300k",
        "max_budget": 300000.00
    }, headers=buyer_headers)
    req_id = r_res.json()["id"]

    off_res = client.post("/offers", json={
        "buyer_request_id": req_id,
        "product_id": prod_id,
        "offered_price": 280000.00,
        "delivery_cost": 2000.00,
        "quantity": 1
    }, headers=seller_headers)
    offer_id = off_res.json()["id"]

    # 1. Buyer accepts offer -> Creates Deal Snapshot
    accept_res = client.post(f"/offers/{offer_id}/accept", headers=buyer_headers)
    assert accept_res.status_code == 200
    deal = accept_res.json()
    deal_id = deal["id"]

    # Verify Deal Snapshot values
    assert float(deal["unit_price"]) == 280000.00
    assert float(deal["delivery_cost"]) == 2000.00
    assert float(deal["total_amount"]) == 282000.00
    assert float(deal["commission_rate"]) == 0.03
    assert float(deal["commission_amount"]) == 8400.00
    assert float(deal["seller_payout_amount"]) == 273600.00

    # 2. Critical rule test: Seller changes product price in inventory
    patch_res = client.patch(f"/products/{prod_id}", json={"price": 350000.00}, headers=seller_headers)
    assert patch_res.status_code == 200

    # Verify deal snapshot price NEVER changed
    deal_check = client.get(f"/deals/{deal_id}", headers=buyer_headers).json()
    assert float(deal_check["unit_price"]) == 280000.00
    assert float(deal_check["total_amount"]) == 282000.00

    # 3. Create Order from Deal
    order_payload = {
        "deal_id": deal_id,
        "shipping_address": "House 12, Street 4, Clifton Block 2",
        "shipping_city": "Karachi",
        "contact_phone": "+92 300 1234567",
        "idempotency_key": "idemp-xps-1"
    }
    ord_res = client.post("/orders", json=order_payload, headers=buyer_headers)
    assert ord_res.status_code == 201
    order = ord_res.json()
    order_id = order["id"]
    assert order["status"] == "pending"
    assert float(order["total_amount"]) == 282000.00

    # 4. Verify inventory was decremented atomically (was 2, now 1)
    prod_check = client.get(f"/products/{prod_id}", headers=seller_headers).json()
    assert prod_check["stock"] == 1

    # 5. Idempotency test: duplicate order submission returns existing order
    dup_res = client.post("/orders", json=order_payload, headers=buyer_headers)
    assert dup_res.status_code == 201 or dup_res.status_code == 200
    assert dup_res.json()["id"] == order_id

    # 6. Order status transitions
    # Invalid transition (pending -> delivered directly without shipping)
    inv_res = client.patch(f"/orders/{order_id}/status", json={"status": "delivered"}, headers=seller_headers)
    assert inv_res.status_code == 400

    # Valid step 1: pending -> confirmed
    s1 = client.patch(f"/orders/{order_id}/status", json={"status": "confirmed"}, headers=seller_headers)
    assert s1.status_code == 200
    assert s1.json()["status"] == "confirmed"
