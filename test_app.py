from app import app, APP_VERSION

client = app.test_client()


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert b"QuickCart" in response.data


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"
    assert response.json["version"] == APP_VERSION


def test_products():
    response = client.get("/products")
    assert response.status_code == 200
    assert len(response.json) == 3