from fastapi import APIRouter

test_api = APIRouter()

@test_api.get("/")
def test():
    return "hello world"
