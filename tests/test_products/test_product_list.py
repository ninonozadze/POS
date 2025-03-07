from uuid import uuid4

from fastapi.testclient import TestClient


def test_product_list_multiple(client: TestClient) -> None:
    product1 = {"name": "grape", "price": 12.5, "id": str(uuid4())}
    product2 = {"name": "pear", "price": 18.0, "id": str(uuid4())}

    client.post("/products", json=product1)
    client.post("/products", json=product2)

    response = client.get("/products")
    assert response.status_code == 200
    products = response.json()["products"]

    assert any(p["id"] == product1["id"] for p in products)
    assert any(p["id"] == product2["id"] for p in products)

def test_product_list_empty(client: TestClient) -> None:
    response = client.get("/products")
    assert response.status_code == 200
    products = response.json()["products"]
    assert len(products) == 0
