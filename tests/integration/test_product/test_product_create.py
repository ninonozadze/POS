
import uuid

from fastapi.testclient import TestClient


def test_product_creation(client: TestClient) -> None:
    product_json = {"name": f"product-{uuid.uuid4()}", "price": 10.5}

    response = client.post("/products", json=product_json)
    assert response.status_code == 201, \
        (f"Unexpected status code: {response.status_code}, "
         f"response: {response.text}")

    returned_product = response.json()
    assert "id" in returned_product
    assert returned_product["name"] == product_json["name"]
    assert returned_product["price"] == product_json["price"]

