from datetime import datetime
from uuid import UUID, uuid4

from app.domain.dto.shift_dto import OpenShiftRequest, ShiftResponse
from app.domain.models.shift import Shift
from app.domain.shared.status import Status


def test_open_shift_request_valid():
    data = {
        "cashier_id": uuid4()
    }
    request = OpenShiftRequest(**data)
    assert isinstance(request.cashier_id, UUID)


def test_shift_response_valid():
    shift_data = {
        "id": uuid4(),
        "shift_number": 1,
        "cashier_id": uuid4(),
        "start_time": datetime(2025, 3, 28, 9, 0),
        "end_time": datetime(2025, 3, 28, 17, 0),
        "status": Status.OPEN
    }
    response = ShiftResponse(**shift_data)
    assert response.shift_number == 1
    assert isinstance(response.start_time, datetime)
    assert isinstance(response.end_time, datetime)
    assert response.status == Status.OPEN


def test_shift_response_with_no_end_time():
    shift_data = {
        "id": uuid4(),
        "shift_number": 1,
        "cashier_id": uuid4(),
        "start_time": datetime(2025, 3, 28, 9, 0),
        "status": Status.OPEN
    }
    response = ShiftResponse(**shift_data)
    assert response.end_time is None


def test_shift_response_from_domain():
    shift = Shift(
        id=uuid4(),
        shift_number=1,
        cashier_id=uuid4(),
        start_time=datetime.now(),
        end_time=None,
        status=Status.OPEN,
    )

    shift_response = ShiftResponse.from_domain(shift)

    assert shift_response.id == shift.id
    assert shift_response.shift_number == shift.shift_number
    assert shift_response.cashier_id == shift.cashier_id
    assert shift_response.start_time == shift.start_time
    assert shift_response.end_time == shift.end_time
    assert shift_response.status == shift.status


def test_shift_response_model_validate():
    shift_data = {
        "id": uuid4(),
        "shift_number": 1,
        "cashier_id": uuid4(),
        "start_time": datetime(2025, 3, 28, 9, 0),
        "status": Status.OPEN
    }

    response = ShiftResponse.model_validate(shift_data)
    assert isinstance(response, ShiftResponse)
    assert response.id == shift_data["id"]
    assert response.shift_number == shift_data["shift_number"]
    assert response.cashier_id == shift_data["cashier_id"]
    assert response.start_time == shift_data["start_time"]
    assert response.status == shift_data["status"]


def test_shift_response_model_validate_with_dict():
    shift_data = {
        "id": "42ccb54f-6b2c-494c-9351-0bd4c6e6a983",
        "shift_number": 1,
        "cashier_id": "8efddff6-9ef3-47b8-9034-e34f9867ffde",
        "start_time": datetime(2025, 3, 28, 9, 0).isoformat(),
        "status": Status.OPEN.name
    }

    response = ShiftResponse.model_validate(shift_data)
    assert isinstance(response, ShiftResponse)
    assert response.id == UUID("42ccb54f-6b2c-494c-9351-0bd4c6e6a983")
    assert response.shift_number == 1
    assert isinstance(response.start_time, datetime)
    assert response.status == Status.OPEN
    assert response.cashier_id == UUID("8efddff6-9ef3-47b8-9034-e34f9867ffde")
    assert response.end_time is None

def test_shift_response_model_validate_with_shift_object():
    shift = Shift(
        id=uuid4(),
        shift_number=1,
        cashier_id=uuid4(),
        start_time=datetime(2025, 3, 28, 9, 0),
        end_time=None,
        status=Status.OPEN,
    )

    response = ShiftResponse.model_validate(shift)

    assert isinstance(response, ShiftResponse)
    assert response.id == shift.id
    assert response.shift_number == shift.shift_number
    assert response.cashier_id == shift.cashier_id
    assert response.start_time == shift.start_time
    assert response.end_time == shift.end_time
    assert response.status == shift.status
