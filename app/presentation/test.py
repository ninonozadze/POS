from typing import Any

from fastapi import APIRouter

test_api = APIRouter()

@test_api.get("/")
def test() -> Any:
    return "hello world"
