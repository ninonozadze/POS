from uuid import uuid4

from fastapi.testclient import TestClient


def test_product_creation_1(client: TestClient) -> None:
    uuid = str(uuid4())
    product_json = {"name": "apple", "price": 10.5, "id": uuid}

    response = client.post("/products", json=product_json)
    assert response.status_code == 201
    returned_product = response.json()
    fields = ["name", "price", "id"]

    for field in fields:
        assert returned_product[field] == product_json[field]

def test_product_creation_2(client: TestClient) -> None:
    decoy_json = {"name": "apple", "price": 10.5, "id": str(uuid4())}
    client.post("/products", json=decoy_json)

    product_json = {"name": "apple", "price": 20, "id": str(uuid4())}
    returned_product = client.post("/products", json=product_json).json()
    fields = ["name", "price", "id"]

    for field in fields:
        assert returned_product[field] == product_json[field]

def test_product_creation_3(client: TestClient) -> None:
    uuid = str(uuid4())
    product_json = {"name": "apple", "price": 5.5, "id": uuid}
    response = client.post("/products", json=product_json)
    assert response.status_code == 201

    same_id_product = {"name": "peach", "price": 20, "id": uuid}
    response = client.post("/products", json=same_id_product)
    assert response.status_code == 409

def test_product_creation_4(client: TestClient) -> None:
    product_json = {"name": "apple", "price": 5.5, "id": str(uuid4())}
    response = client.post("/products", json=product_json)
    assert response.status_code == 201

    same_name_product = {"name": "apple", "price": 20, "id": str(uuid4())}
    response = client.post("/products", json=same_name_product)
    assert response.status_code == 409
