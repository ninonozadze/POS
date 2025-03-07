from uuid import uuid4

from fastapi.testclient import TestClient


def test_product_get_1(client: TestClient) -> None:
    product_json = {"name": f"apple-{uuid4()}", "price": 13.1}
    response = client.post("/products", json=product_json)
    assert response.status_code == 201
    uuid = response.json()["id"]

    response = client.get(f"/products/{uuid}")
    assert response.status_code == 200
    returned_product = response.json()

    assert returned_product["name"] == product_json["name"]
    assert returned_product["price"] == 13.1
    assert returned_product["id"] == uuid
