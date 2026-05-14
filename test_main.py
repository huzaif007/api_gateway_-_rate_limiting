import pytest
from fastapi.testclient import TestClient
from main import app, redis_client

client = TestClient(app)

def test_gateway_allows_normal_traffic():
    # Delete the exact IP address the test browser uses
    redis_client.delete("rate_limit:testclient")
    
    # Make 4 rapid requests, and print exactly which one fails
    for i in range(4):
        response = client.get("/")
        # If this fails, it will print the custom message telling us the exact loop number
        assert response.status_code == 200, f"FAILED ON REQUEST #{i + 1}! Tokens left: {response.headers.get('X-RateLimit-Remaining')}"

def test_gateway_blocks_attackers():
    redis_client.delete("rate_limit:testclient")
    
    for i in range(5):
        response = client.get("/")
        assert response.status_code == 200, f"ATTACKER SETUP FAILED ON REQUEST #{i + 1}"
        
    response = client.get("/")
    assert response.status_code == 429