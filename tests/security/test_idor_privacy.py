from fastapi.testclient import TestClient
from app.core.security import create_access_token

def test_idor_product_modification_blocked(
    client: TestClient,
    seller_headers: dict
):
    # Create product under seller 1
    p = client.post("/products", json={
        "title": "Seller 1 Gaming Chair",
        "category_id": 10,
        "price": 45000.00,
        "stock": 2,
        "condition": "new",
        "description": "Ergonomic chair"
    }, headers=seller_headers).json()
    prod_id = p["id"]

    # Generate token for unrelated seller 2
    seller_2_headers = {"Authorization": f"Bearer {create_access_token({'sub': '999', 'is_admin': False})}"}

    # Seller 2 attempts to patch Seller 1's product -> MUST BE 403 Forbidden
    patch_res = client.patch(f"/products/{prod_id}", json={"price": 1000.00}, headers=seller_2_headers)
    assert patch_res.status_code == 403

def test_idor_deal_view_blocked(
    client: TestClient,
    seller_headers: dict,
    buyer_headers: dict
):
    p = client.post("/products", json={
        "title": "Secret Test Device",
        "category_id": 1,
        "price": 50000.00,
        "stock": 1,
        "condition": "new",
        "description": "Private deal device"
    }, headers=seller_headers).json()

    r = client.post("/buyer-requests", json={
        "original_request": "Secret Device",
        "max_budget": 50000.00
    }, headers=buyer_headers).json()

    off = client.post("/offers", json={
        "buyer_request_id": r["id"],
        "product_id": p["id"],
        "offered_price": 50000.00
    }, headers=seller_headers).json()

    deal = client.post(f"/offers/{off['id']}/accept", headers=buyer_headers).json()
    deal_id = deal["id"]

    # Unrelated user attempts to view deal
    intruder_headers = {"Authorization": f"Bearer {create_access_token({'sub': '888', 'is_admin': False})}"}
    view_res = client.get(f"/deals/{deal_id}", headers=intruder_headers)
    assert view_res.status_code == 403
