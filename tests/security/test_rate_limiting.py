from fastapi.testclient import TestClient

def test_ai_endpoint_rate_limiting(
    client: TestClient,
    buyer_headers: dict
):
    # AI limit is 10 requests / min / authenticated user
    # Send 10 valid requests
    for _ in range(10):
        res = client.post("/ai/analyze-requirement", json={"text": "Looking for iPad Pro"}, headers=buyer_headers)
        assert res.status_code == 200

    # 11th request must receive HTTP 429 with Retry-After header
    res_blocked = client.post("/ai/analyze-requirement", json={"text": "Looking for iPad Pro"}, headers=buyer_headers)
    assert res_blocked.status_code == 429
    assert "Retry-After" in res_blocked.headers
    data = res_blocked.json()
    assert "retry_after" in data
    assert "rate limit exceeded" in data["detail"].lower()

def test_login_rate_limiting(client: TestClient):
    # Login allows 5 attempts / 15 minutes per account identifier
    test_email = "brute_target@example.com"
    for _ in range(5):
        client.post("/auth/login", json={"email": test_email, "password": "WrongPassword1!"})

    # 6th attempt must be blocked by rate limiter
    blocked = client.post("/auth/login", json={"email": test_email, "password": "WrongPassword1!"})
    assert blocked.status_code == 429
    assert "Retry-After" in blocked.headers
