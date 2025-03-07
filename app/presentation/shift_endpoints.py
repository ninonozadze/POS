import sqlite3
from typing import Any, Dict
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.domain.dto.shift_dto import OpenShiftRequest
from app.infra.repositories.shift_repository import ShiftRepository
from app.service.shift_service import ShiftService

shifts_api = APIRouter()


def shift_service() -> ShiftService:
    conn = sqlite3.Connection("db.sqlite3")
    conn.row_factory = sqlite3.Row
    repo = ShiftRepository(conn)
    repo.create_table()
    return ShiftService(repo)

@shifts_api.post("")
def open_shift(
    request: OpenShiftRequest, 
    service: ShiftService = Depends(shift_service)
) -> JSONResponse:
    try:
        shift = service.open_shift(request.cashier_id)
        status_code = 201
        content: Dict[str, Any] = {
            "id": str(shift.id),
            "shift_number": shift.shift_number,
            "cashier_id": str(shift.cashier_id),
            "start_time": shift.start_time.isoformat(),
            "status": shift.status.value
        }
    except ValueError as e:
        status_code = 400
        content = {"error": {"message": str(e)}}
    except sqlite3.DatabaseError as e:
        status_code = 500
        content = {"error": {"message": str(e)}}

    return JSONResponse(status_code=status_code, content=content)


@shifts_api.post("/{shift_id}/close")
def close_shift(
    shift_id: UUID,
    service: ShiftService = Depends(shift_service)
) -> JSONResponse:
    try:
        shift = service.close_shift(shift_id)
        status_code = 200
        content: Dict[str, Any] = {
            "id": str(shift.id),
            "shift_number": shift.shift_number,
            "cashier_id": str(shift.cashier_id),
            "start_time": shift.start_time.isoformat(),
            "end_time": shift.end_time.isoformat() if shift.end_time else None,
            "status": shift.status.value
        }
    except ValueError as e:
        status_code = 400
        content = {"error": {"message": str(e)}}
    except sqlite3.DatabaseError as e:
        status_code = 500
        content = {"error": {"message": str(e)}}

    return JSONResponse(status_code=status_code, content=content)


@shifts_api.get("/{shift_id}")
def get_shift(
    shift_id: UUID,
    service: ShiftService = Depends(shift_service)
) -> JSONResponse:
    try:
        shift = service.get_shift(shift_id)
        if not shift:
            status_code = 404
            content = {"error":
                           {"message": f"Shift with id<{shift_id}> does not exist."}
                       }
        else:
            status_code = 200
            content = {
                "shift": {
                    "id": str(shift.id),
                    "shift_number": str(shift.shift_number),
                    "cashier_id": str(shift.cashier_id),
                    "start_time": shift.start_time.isoformat(),
                    "end_time": shift.end_time.isoformat() if shift.end_time else "",
                    "status": shift.status.value
                }
            }
    except sqlite3.DatabaseError as e:
        status_code = 500
        content = {"error": {"message": str(e)}}

    return JSONResponse(status_code=status_code, content=content)