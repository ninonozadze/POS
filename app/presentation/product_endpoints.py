import sqlite3
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union, cast
from uuid import UUID

from fastapi import APIRouter, Body, Depends
from fastapi.responses import JSONResponse

from app.domain.dto.product_dto import CreateProductRequest
from app.infra.repositories.product_repository import ProductRepository
from app.service.product_service import ProductService
from app.domain.models.product import Product

# to be included in main router
products_api = APIRouter()


def product_service() -> ProductService:
    # Temporary solution by creating connection locally
    conn = sqlite3.Connection("db.sqlite3")
    conn.row_factory = sqlite3.Row
    repo = ProductRepository(conn)
    repo.create_table()
    return ProductService(repo)


@products_api.post("")  # type: ignore
def create_products(
    request: CreateProductRequest, service: ProductService = Depends(product_service)
) -> JSONResponse:
    try:
        product = service.add_product(name=request.name, price=request.price)
        status_code = 201
        content: Dict[str, Any] = {
            "name": product.name,
            "price": product.price,
            "id": str(product.id)
        }
    except sqlite3.DatabaseError as e:
        status_code = 500
        content = {"error": {"message": str(e)}}

    return JSONResponse(status_code=status_code, content=content)


@products_api.get("")  # type: ignore
def list_products(service: ProductService = Depends(product_service)) -> JSONResponse:
    products: List[Product] = service.list_products()
    content: Dict[str, List[Product]] = {"products": products}
    return JSONResponse(status_code=200, content=content)


@products_api.get("/{id}")  # type: ignore
def get_product(
    product_id: UUID, service: ProductService = Depends(product_service)
) -> JSONResponse:
    product = service.get_product(product_id)
    if product is None:
        status_code = 404
        content: Dict[str, Any] = {
            "error": {"message": f"Product with id<{product_id}> does not exist."}
        }
    else:
        status_code = 200
        content = {
            "product": {
                "id": str(product.id),
                "name": product.name,
                "price": str(product.price),
            }
        }

    return JSONResponse(status_code=status_code, content=content)


@products_api.patch("/{id}")  # type: ignore
def update_price(
    product_id: UUID,
    price: Decimal = Body(..., embed=True),
    service: ProductService = Depends(product_service),
) -> JSONResponse:
    try:
        service.update_price(product_id, price)
    except ValueError as e:
        return JSONResponse(status_code=404, content={"error": {"message": str(e)}})
    return JSONResponse(
        status_code=204,
        content={"success": {"message": "Product price updated successfully"}},
    )