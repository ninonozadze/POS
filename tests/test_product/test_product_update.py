from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient


def test_product_update_price_lower(client: TestClient) -> None:
    product_json = {"name": "peach", "price": 40.0}
    create_response = client.post("/products", json=product_json)
    assert create_response.status_code == 201
    product_id = create_response.json()["id"]
    print(f"/products/{product_id}")

    new_price = 20.0
    response = client.patch(f"/products/{product_id}", json={"price": new_price})
    assert response.status_code == 200

    get_response = client.get(f"/products/{product_id}")
    assert get_response.status_code == 200
    updated_product = get_response.json()["product"]

    assert Decimal(updated_product["price"]) == Decimal(new_price)

def test_product_update_price_not_found(client: TestClient) -> None:
    response = client.patch(f"/products/{uuid4()}", json={"price": 99.99})
    assert response.status_code == 404
