from uuid import uuid4

from fastapi.testclient import TestClient


def test_product_get_1(client: TestClient) -> None:
    uuid = str(uuid4())
    product_json = {"name": "apple", "price": 13.1, "id": uuid}
    response = client.post("/products", json=product_json)
    assert response.status_code == 201

    response = client.get(f"/products/{uuid}")
    assert response.status_code == 200
    returned_product = response.json()

    assert returned_product["name"] == "apple"
    assert returned_product["price"] == 13.1
    assert returned_product["id"] == uuid


def test_product_get_existing(client: TestClient) -> None:
    product_json = {"name": "banana", "price": 15.0, "id": str(uuid4())}
    create_response = client.post("/products", json=product_json)
    assert create_response.status_code == 201
    product_id = create_response.json()["id"]

    response = client.get(f"/products/{product_id}")
    assert response.status_code == 200
    returned_product = response.json()["product"]

    assert returned_product["id"] == product_json["id"]
    assert returned_product["name"] == product_json["name"]
    assert returned_product["price"] == product_json["price"]


def test_product_get_existing_different(client: TestClient) -> None:
    product_json = {"name": "orange", "price": 8.5, "id": str(uuid4())}
    create_response = client.post("/products", json=product_json)
    assert create_response.status_code == 201
    product_id = create_response.json()["id"]

    response = client.get(f"/products/{product_id}")
    assert response.status_code == 200
    returned_product = response.json()["product"]

    assert returned_product["id"] == product_json["id"]
    assert returned_product["name"] == product_json["name"]
    assert returned_product["price"] == product_json["price"]


def test_product_get_not_found(client: TestClient) -> None:
    response = client.get(f"/products/{uuid4()}")
    assert response.status_code == 404