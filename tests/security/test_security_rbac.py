from fastapi.testclient import TestClient

def test_unauthenticated_request_blocked(client: TestClient):
    res = client.get("/users/me")
    assert res.status_code == 401

def test_admin_routes_forbidden_for_regular_users(
    client: TestClient,
    buyer_headers: dict,
    seller_headers: dict
):
    # Buyer attempts to access admin analytics
    res1 = client.get("/admin/analytics", headers=buyer_headers)
    assert res1.status_code == 403

    # Seller attempts to access admin audit logs
    res2 = client.get("/admin/audit-logs", headers=seller_headers)
    assert res2.status_code == 403

def test_admin_routes_allowed_for_admin(
    client: TestClient,
    admin_headers: dict
):
    res = client.get("/admin/analytics", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()
    assert "gross_transaction_value" in data
    assert "commission_revenue" in data

def test_forged_or_invalid_jwt(client: TestClient):
    headers = {"Authorization": "Bearer invalid.jwt.token"}
    res = client.get("/users/me", headers=headers)
    assert res.status_code == 401
