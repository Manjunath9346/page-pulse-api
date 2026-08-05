from fastapi.testclient import TestClient
from main import app
import time

client = TestClient(app)

# 1. Test the Homepage (now returns HTML)
def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert "Page Pulse" in response.text
    assert "Digital Heroes" in response.text

# 2. Test Invalid URL (should fail with 422)
def test_invalid_url():
    response = client.post("/audit", json={"url": "not_a_url"})
    assert response.status_code == 422

# 3. Test Valid URL (should work)
def test_valid_url():
    response = client.post("/audit", json={"url": "https://google.com"})
    assert response.status_code == 200
    assert "status_code" in response.json()
    assert "response_time_ms" in response.json()

# 4. Test Caching (second request should be faster)
def test_caching():
    start = time.time()
    client.post("/audit", json={"url": "https://google.com"})
    time1 = time.time() - start
    
    start = time.time()
    response2 = client.post("/audit", json={"url": "https://google.com"})
    time2 = time.time() - start
    
    assert response2.json()["cached"] == True

# 5. Test API Status Endpoint (contains credit)
def test_api_status():
    response = client.get("/api")
    assert response.status_code == 200
    assert response.json()["credit"] == "Built for Digital Heroes Training Task"