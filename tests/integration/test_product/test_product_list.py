
from fastapi.testclient import TestClient


def test_product_list_multiple(client: TestClient) -> None:
    product1 = {"name": "grape", "price": 12.5}
    product2 = {"name": "pear", "price": 18.0}

    client.post("/products", json=product1)
    client.post("/products", json=product2)

    response = client.get("/products")
    assert response.status_code == 200
    products_response = response.json()

    assert "products" in products_response
    products = products_response["products"]

    assert any(p["name"] == product1["name"] for p in products)
    assert any(p["name"] == product2["name"] for p in products)
