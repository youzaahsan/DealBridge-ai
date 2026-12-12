from fastapi.testclient import TestClient
from app.core.security import create_access_token

def test_inventory_overselling_protection(
    client: TestClient,
    seller_headers: dict,
    buyer_headers: dict
):
    """
    Verify concurrency / overselling protection:
    If product has stock = 1 and two deals exist,
    only ONE order can be placed; the second is strictly blocked with insufficient inventory.
    """
    # 1. Create product with stock = 1
    p_res = client.post("/products", json={
        "title": "Rare Collector Edition GPU",
        "category_id": 4,
        "price": 200000.00,
        "stock": 1,  # ONLY ONE IN STOCK
        "condition": "new",
        "description": "Single unit available"
    }, headers=seller_headers)
    prod_id = p_res.json()["id"]

    # 2. Buyer 1 creates request & receives offer
    r1 = client.post("/buyer-requests", json={"original_request": "Need GPU", "max_budget": 200000.00}, headers=buyer_headers).json()
    off1 = client.post("/offers", json={
        "buyer_request_id": r1["id"],
        "product_id": prod_id,
        "offered_price": 200000.00,
        "quantity": 1
    }, headers=seller_headers).json()
    deal1 = client.post(f"/offers/{off1['id']}/accept", headers=buyer_headers).json()

    # 3. Buyer 2 (second user) setup
    b2_token = create_access_token({"sub": "777", "email": "buyer2@test.com", "is_admin": False})
    b2_headers = {"Authorization": f"Bearer {b2_token}"}
    r2 = client.post("/buyer-requests", json={"original_request": "Need GPU too", "max_budget": 200000.00}, headers=b2_headers).json()
    off2 = client.post("/offers", json={
        "buyer_request_id": r2["id"],
        "product_id": prod_id,
        "offered_price": 200000.00,
        "quantity": 1
    }, headers=seller_headers).json()

    # 4. First order is placed by Buyer 1 -> SUCCEEDS and reduces stock to 0
    ord1_res = client.post("/orders", json={
        "deal_id": deal1["id"],
        "shipping_address": "Address 1, Karachi",
        "contact_phone": "+92 300 1111111"
    }, headers=buyer_headers)
    assert ord1_res.status_code == 201

    # Verify product stock is now 0
    prod_check = client.get(f"/products/{prod_id}", headers=seller_headers).json()
    assert prod_check["stock"] == 0

    # 5. Buyer 2 attempts to accept offer or place order -> MUST BE BLOCKED
    # Offer acceptance checks stock and fails
    accept_b2 = client.post(f"/offers/{off2['id']}/accept", headers=b2_headers)
    assert accept_b2.status_code == 409
    assert "insufficient" in accept_b2.json()["detail"].lower()

    # Final verification: Stock never drops below 0!
    prod_final = client.get(f"/products/{prod_id}", headers=seller_headers).json()
    assert prod_final["stock"] == 0
