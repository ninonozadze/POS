import sqlite3
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.domain.dto.product_dto import (
    CreateProductRequest,
    ProductResponse,
    ProductsListResponse,
    UpdatePriceRequest,
)
from app.exceptions import DatabaseError, DuplicateResourceError, ResourceNotFoundError
from app.infra.dependencies import get_products_service
from app.service.product_service import ProductService

# Router
products_api = APIRouter()


@products_api.post("", response_model=ProductResponse, status_code=201)
def create_product(
        request: CreateProductRequest,
        service: ProductService = Depends(get_products_service)
) -> ProductResponse:
    try:
        # Check if product with same name already exists
        existing_products = service.list_products()
        for product in existing_products:
            if product.name.lower() == request.name.lower():
                raise DuplicateResourceError("Product", "name", request.name)

        # Create the product
        product = service.add_product(name=request.name, price=request.price)
        return ProductResponse.model_validate(product)

    except sqlite3.DatabaseError as e:
        raise DatabaseError(str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@products_api.get("", response_model=ProductsListResponse)
def list_products(
        service: ProductService = Depends(get_products_service)
) -> ProductsListResponse:
    products = service.list_products()
    return ProductsListResponse(
        products=[ProductResponse.model_validate(product) for product in products]
    )


@products_api.get("/{product_id}", response_model=ProductResponse)
def get_product(
        product_id: UUID,
        service: ProductService = Depends(get_products_service)
) -> ProductResponse:
    product = service.get_product(product_id)
    if product is None:
        raise ResourceNotFoundError("Product", str(product_id))

    return ProductResponse.model_validate(product)


@products_api.patch("/{product_id}", response_model=ProductResponse)
def update_price(
        product_id: UUID,
        request: UpdatePriceRequest,
        service: ProductService = Depends(get_products_service),
) -> ProductResponse:
    try:
        product = service.update_price(product_id, request.price)
        return ProductResponse.model_validate(product)
    except ValueError:
        raise ResourceNotFoundError("Product", str(product_id))
