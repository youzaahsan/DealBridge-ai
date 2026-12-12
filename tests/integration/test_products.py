from fastapi.testclient import TestClient

def test_list_categories(client: TestClient):
    res = client.get("/categories")
    assert res.status_code == 200
    categories = res.json()
    assert len(categories) > 0
    names = [c["name"] for c in categories]
    assert "Smartphones" in names
    assert "Laptops" in names

def test_create_product_and_private_price_protection(
    client: TestClient,
    seller_headers: dict,
    buyer_headers: dict
):
    # 1. Seller creates product
    prod_payload = {
        "title": "Apple iPhone 15 Pro Max 256GB",
        "description": "Brand new sealed in box with 1-year Apple care.",
        "category_id": 1,
        "brand": "Apple",
        "model": "iPhone 15 Pro Max",
        "price": 350000.00,
        "private_min_price": 320000.00,  # CRITICAL PRIVATE FIELD
        "stock": 4,
        "condition": "new",
        "location": "Karachi",
        "delivery_options": "Same-day rider delivery in Karachi"
    }
    res = client.post("/products", json=prod_payload, headers=seller_headers)
    assert res.status_code == 201
    prod_data = res.json()
    prod_id = prod_data["id"]
    assert float(prod_data["private_min_price"]) == 320000.00  # Visible to owner

    # 2. Public / Anonymous fetches product: private_min_price MUST be absent
    pub_res = client.get(f"/products/{prod_id}")
    assert pub_res.status_code == 200
    pub_data = pub_res.json()
    assert "private_min_price" not in pub_data or pub_data["private_min_price"] is None

    # 3. Buyer fetches product: private_min_price MUST be absent
    buyer_res = client.get(f"/products/{prod_id}", headers=buyer_headers)
    assert buyer_res.status_code == 200
    b_data = buyer_res.json()
    assert "private_min_price" not in b_data or b_data["private_min_price"] is None

    # 4. Search endpoint includes product without private_min_price
    search_res = client.get(f"/products?q=iPhone+15&min_price=300000")
    assert search_res.status_code == 200
    items = search_res.json()
    assert any(i["id"] == prod_id for i in items)
    for i in items:
        assert "private_min_price" not in i or i["private_min_price"] is None
