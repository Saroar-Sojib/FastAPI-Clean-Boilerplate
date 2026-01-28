from typing import Type, Generic, TypeVar, List, Callable, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.schemas.base import BaseFilter
from app.common.services.base_service import BaseService

CreateSchemaType = TypeVar("CreateSchemaType")
UpdateSchemaType = TypeVar("UpdateSchemaType")
ResponseSchemaType = TypeVar("ResponseSchemaType")


def create_base_router(
        prefix: str,
        tags: List[str],
        service_class: Type[BaseService],
        create_schema: Type[CreateSchemaType],
        update_schema: Type[UpdateSchemaType],
        response_schema: Type[ResponseSchemaType],
        get_db_dependency: Callable[[], Any]  # Add this parameter
) -> APIRouter:
    """Factory function to create CRUD routers"""

    router = APIRouter(prefix=prefix, tags=tags)

    @router.post("/", response_model=response_schema)
    async def create(
            data: create_schema,
            db: AsyncSession = Depends(get_db_dependency)  # Use the dependency
    ):
        service = service_class(db)
        return await service.create(data)

    @router.get("/{id}", response_model=response_schema)
    async def get_by_id(
            id: int,
            db: AsyncSession = Depends(get_db_dependency)  # Use the dependency
    ):
        service = service_class(db)
        return await service.get_by_id(id)

    @router.get("/", response_model=dict)
    async def get_list(
            is_active: bool = Query(None),
            page: int = Query(1, ge=1),
            page_size: int = Query(10, ge=1, le=100),
            db: AsyncSession = Depends(get_db_dependency)  # Use the dependency
    ):
        service = service_class(db)
        filters = BaseFilter(
            is_active=is_active,
            page=page,
            page_size=page_size
        )
        return await service.get_list(filters)

    @router.put("/{id}", response_model=response_schema)
    async def update(
            id: int,
            data: update_schema,
            db: AsyncSession = Depends(get_db_dependency)  # Use the dependency
    ):
        service = service_class(db)
        return await service.update(id, data)

    @router.delete("/{id}")
    async def delete(
            id: int,
            db: AsyncSession = Depends(get_db_dependency)  # Use the dependency
    ):
        service = service_class(db)
        return await service.delete(id)

    return router