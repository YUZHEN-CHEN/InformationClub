import requests

def test_api_response():
    url = "https://api.example.com/data"
    response = requests.get(url)
    
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"
    
    data = response.json()
    assert "key" in data, "Response JSON does not contain 'key'"
    assert data["key"] == "expected_value", f"Expected 'key' to be 'expected_value', got {data['key']}"