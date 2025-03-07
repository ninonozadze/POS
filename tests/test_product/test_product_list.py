from uuid import uuid4

from fastapi.testclient import TestClient


def test_product_list_multiple(client: TestClient) -> None:
    product1 = {"name": "grape", "price": 12.5}
    product2 = {"name": "pear", "price": 18.0}

    client.post("/products", json=product1)
    client.post("/products", json=product2)

    response = client.get("/products")
    assert response.status_code == 200
    products = response.json()

    assert any(p["name"] == product1["name"] for p in products)
    assert any(p["name"] == product2["name"] for p in products)

def test_product_list_empty(client: TestClient) -> None:
    response = client.get("/products")
    assert response.status_code == 200
    products = response.json()
    assert len(products) == 0
