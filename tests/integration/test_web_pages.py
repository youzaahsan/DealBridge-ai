from html import unescape

from fastapi.testclient import TestClient


def test_homepage_renders_successfully(client: TestClient):
    response = client.get("/")
    page_html = unescape(response.text)

    assert response.status_code == 200
    assert "DealBridge" in page_html
    assert "Explore Popular Categories" in page_html
    assert "Developed & Designed by Youza Ahsan" in page_html
    assert "An AI-powered marketplace platform designed to connect customers and businesses." in page_html
    assert '<meta name="author" content="Youza Ahsan">' in response.text
    assert "flex flex-col md:flex-row md:items-end md:justify-between gap-5" in response.text
    assert "text-center md:text-right" in response.text
    assert 'id="hero-search-form"' in response.text
    assert 'action="/search-page"' in response.text
    assert 'id="hero-search-input"' in response.text
    assert "Describe the product you're looking for..." in page_html
    assert 'id="hero-section"' in response.text
    assert 'id="feature-cards-section"' in response.text
    assert 'id="cinema-story-stage"' in response.text
    assert 'id="cinema-split-showcase"' in response.text
    assert 'id="cinema-final-cta"' in response.text
    assert 'gsap.min.js' in response.text
    assert 'ScrollTrigger.min.js' in response.text
    assert '/static/js/dealbridge_motion.js' in response.text


def test_hero_search_page_query_renders_results(client: TestClient):
    response = client.get("/search-page?q=iPhone")
    assert response.status_code == 200
    assert "All Active Listings" in response.text


def test_docs_and_openapi_are_available(client: TestClient):
    docs_response = client.get("/docs")
    openapi_response = client.get("/openapi.json")

    assert docs_response.status_code == 200
    assert openapi_response.status_code == 200
    assert openapi_response.json()["info"]["title"] == "DealBridge AI"


def test_dashboard_unauthenticated_redirects_to_login(client: TestClient):
    response = client.get("/dashboard", follow_redirects=False)
    assert response.status_code in [302, 307]
    assert response.headers["location"] == "/login"


def test_dashboard_authenticated_renders_successfully(client: TestClient, buyer_headers: dict):
    response = client.get("/dashboard", headers=buyer_headers)
    assert response.status_code == 200
    assert "Dashboard" in response.text
    assert "Welcome back" in response.text
    assert "Overview Cards" not in response.text or "Active Deals" in response.text
    assert "Buyer Mode" in response.text


def test_dashboard_seller_mode_renders_successfully(client: TestClient, seller_headers: dict):
    response = client.get("/dashboard?role=seller", headers=seller_headers)
    assert response.status_code == 200
    assert "Dashboard" in response.text
    assert "Seller Mode" in response.text
    assert "My Inventory Listings" in response.text
