from uuid import uuid4

from fastapi.testclient import TestClient

from app.domain.shared.status import Status


def test_shift_create_1(client: TestClient) -> None:
    cashier_id = str(uuid4())
    shift_json = {"cashier_id": cashier_id, "shift_number": 1}

    response = client.post("/shifts", json=shift_json)
    assert response.status_code == 201
    returned_shift = response.json()
    fields = ["cashier_id", "shift_number", "status"]

    for field in fields:
        assert returned_shift[field] == shift_json[field]

    assert returned_shift["status"] == Status.OPEN.value
    assert "id" in returned_shift
    assert "start_time" in returned_shift
    assert returned_shift["end_time"] is None


def test_shift_create_2(client: TestClient) -> None:
    decoy_json = {"cashier_id": str(uuid4()), "shift_number": 1}
    client.post("/shifts", json=decoy_json)

    shift_json = {"cashier_id": str(uuid4()), "shift_number": 2}
    returned_shift = client.post("/shifts", json=shift_json).json()
    fields = ["cashier_id", "shift_number", "status"]

    for field in fields:
        assert returned_shift[field] == shift_json[field]

    assert returned_shift["status"] == Status.OPEN.value
    assert "id" in returned_shift
    assert "start_time" in returned_shift
    assert returned_shift["end_time"] is None


def test_shift_creation_3(client: TestClient) -> None:
    cashier_id = str(uuid4())
    shift_json = {"cashier_id": cashier_id, "shift_number": 1}

    response = client.post("/shifts", json=shift_json)
    assert response.status_code == 201

    same_shift_number_json = {"cashier_id": cashier_id, "shift_number": 1}
    response = client.post("/shifts", json=same_shift_number_json)
    assert response.status_code == 409

