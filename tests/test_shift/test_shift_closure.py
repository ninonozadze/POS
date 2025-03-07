from datetime import datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from app.domain.shared.status import Status


def test_shift_closure(client: TestClient) -> None:
    cashier_id = str(uuid4())
    shift_json = {"cashier_id": cashier_id, "shift_number": 1}

    response = client.post("/shifts", json=shift_json)
    assert response.status_code == 201
    shift_id = response.json()["id"]

    close_response = client.patch(f"/shifts/{shift_id}/close")
    assert close_response.status_code == 200
    closed_shift = close_response.json()

    assert closed_shift["status"] == Status.CLOSED.value
    assert closed_shift["end_time"] is not None
    assert (datetime.fromisoformat(closed_shift["end_time"]) >
            datetime.fromisoformat(closed_shift["start_time"]))