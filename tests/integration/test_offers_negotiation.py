from fastapi.testclient import TestClient

def test_offer_and_negotiation_workflow(
    client: TestClient,
    seller_headers: dict,
    buyer_headers: dict
):
    # Setup product and request
    p_res = client.post("/products", json={
        "title": "Sony WH-1000XM5 Headphones",
        "description": "Active noise cancelling",
        "category_id": 5,
        "price": 85000.00,
        "stock": 3,
        "condition": "new"
    }, headers=seller_headers)
    prod_id = p_res.json()["id"]

    r_res = client.post("/buyer-requests", json={
        "original_request": "Need Sony headphones under 85k",
        "title": "Sony XM5",
        "max_budget": 85000.00
    }, headers=buyer_headers)
    req_id = r_res.json()["id"]

    # 1. Seller submits offer
    offer_payload = {
        "buyer_request_id": req_id,
        "product_id": prod_id,
        "offered_price": 82000.00,
        "delivery_cost": 1000.00,
        "message": "Official warranty included with free fast dispatch."
    }
    off_res = client.post("/offers", json=offer_payload, headers=seller_headers)
    assert off_res.status_code == 201
    offer_id = off_res.json()["id"]
    assert off_res.json()["status"] == "pending"

    # 2. Buyer counters offer
    counter_payload = {
        "offered_price": 79000.00,
        "delivery_cost": 0.00,
        "message": "Can you do PKR 79,000 with free delivery?"
    }
    cnt_res = client.post(f"/offers/{offer_id}/counter", json=counter_payload, headers=buyer_headers)
    assert cnt_res.status_code == 200
    assert cnt_res.json()["status"] == "countered"
    assert float(cnt_res.json()["offered_price"]) == 79000.00

    # 3. Seller sends message
    msg_res = client.post(f"/offers/{offer_id}/message", json={
        "message": "Agreed, let's close at 79k with free delivery!"
    }, headers=seller_headers)
    assert msg_res.status_code == 200

    # 4. View offer and verify history is intact
    view_res = client.get(f"/offers/{offer_id}", headers=buyer_headers)
    assert view_res.status_code == 200
    offer_data = view_res.json()
    assert len(offer_data["history"]) >= 2
    assert len(offer_data["negotiation_messages"]) >= 2
