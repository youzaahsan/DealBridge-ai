from fastapi.testclient import TestClient

def test_buyer_request_natural_language_parsing_and_matching(
    client: TestClient,
    seller_headers: dict,
    buyer_headers: dict
):
    # 1. Seller creates a matching product
    prod_payload = {
        "title": "Apple iPhone 15 256GB Blue",
        "description": "Brand new sealed pack in Karachi",
        "category_id": 1,
        "brand": "Apple",
        "model": "iPhone 15",
        "price": 245000.00,
        "stock": 2,
        "condition": "new",
        "location": "Karachi",
        "delivery_options": "Same day delivery in Karachi"
    }
    prod_res = client.post("/products", json=prod_payload, headers=seller_headers)
    assert prod_res.status_code == 201
    prod_id = prod_res.json()["id"]

    # 2. Buyer submits requirement in natural language
    req_payload = {
        "original_request": "I need an iPhone 15, preferably 256GB, new or box pack, budget around PKR 250,000, in Karachi."
    }
    req_res = client.post("/buyer-requests", json=req_payload, headers=buyer_headers)
    assert req_res.status_code == 201
    req_data = req_res.json()
    req_id = req_data["id"]

    # Verify requirement parser extracted values
    assert req_data["brand"] == "Apple"
    assert float(req_data["max_budget"]) == 250000.00
    assert req_data["location"] == "Karachi"
    assert req_data["condition"] == "new"

    # 3. Trigger matching endpoint
    match_res = client.post(f"/buyer-requests/{req_id}/match", json={}, headers=buyer_headers)
    assert match_res.status_code == 200
    matches = match_res.json()
    assert len(matches) > 0

    top_match = matches[0]
    assert top_match["product_id"] == prod_id
    assert float(top_match["total_score"]) >= 75.0
    assert "Matching brand" in top_match["match_reasons"]
    assert "within budget" in top_match["match_reasons"]
