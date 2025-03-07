
from fastapi.testclient import TestClient


def test_product_creation_1(client: TestClient) -> None:
    product_json = {"name": "apple", "price": 10.5}

    response = client.post("/products", json=product_json)
    assert response.status_code == 201
    returned_product = response.json()
    fields = ["name", "price"]

    for field in fields:
        assert returned_product[field] == product_json[field]
