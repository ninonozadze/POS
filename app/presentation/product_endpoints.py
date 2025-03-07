import sqlite3
from typing import Any, Dict, List
from uuid import UUID

from fastapi import APIRouter, Body, Depends
from fastapi.responses import JSONResponse

from app.domain.dto.product_dto import CreateProductRequest
from app.infra.dependencies import get_products_service
from app.service.product_service import ProductService

# to be included in main router
products_api = APIRouter()


@products_api.post("")
def create_products(
        request: CreateProductRequest,
        service: ProductService = Depends(get_products_service)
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
    except ValueError as e:
        status_code = 400
        content = {"error": {"message": str(e)}}

    return JSONResponse(status_code=status_code, content=content)



@products_api.get("")
def list_products(
        service: ProductService = Depends(get_products_service)) -> JSONResponse:
    products: List[Dict[str, str | float]] = []
    for product in service.list_products():
        products.append(product.__dict__)
    return JSONResponse(status_code=200, content=products)


@products_api.get("/{product_id}")
def get_product(
        product_id: UUID, service: ProductService = Depends(get_products_service)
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
                "price": product.price,
            }
        }

    return JSONResponse(status_code=status_code, content=content)


@products_api.patch("/{product_id}")
def update_price(
        product_id: UUID,
        price: float = Body(..., embed=True),
        service: ProductService = Depends(get_products_service),
) -> JSONResponse:
    try:
        product = service.update_price(product_id, price)
        return JSONResponse(
            status_code=200,
            content={"success": {
                "message": "Product price updated successfully"},
                "product": product.__dict__
            },
        )
    except ValueError as e:
        return JSONResponse(status_code=404, content={"error": {"message": str(e)}})
