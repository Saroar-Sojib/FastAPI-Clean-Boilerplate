from typing import TypeVar, Generic, Type, Dict, Any, Optional
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.repositories.base_repository import BaseRepository
from app.common.schemas.base import BaseFilter

ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType")
UpdateSchemaType = TypeVar("UpdateSchemaType")
ResponseSchemaType = TypeVar("ResponseSchemaType")


class BaseService(Generic[ModelType, CreateSchemaType, UpdateSchemaType, ResponseSchemaType]):
    def __init__(self, model: Type[ModelType], db: AsyncSession):
        self.model = model
        self.db = db
        self.repository = BaseRepository(model, db)

    async def create(self, data: CreateSchemaType) -> ResponseSchemaType:
        create_data = data.model_dump(exclude_unset=True)
        instance = await self.repository.create(create_data)
        return self._to_response_schema(instance)

    async def get_by_id(self, id: int) -> ResponseSchemaType:
        instance = await self.repository.get_by_id(id)
        if not instance:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{self.model.__name__} not found"
            )
        return self._to_response_schema(instance)

    async def update(self, id: int, data: UpdateSchemaType) -> ResponseSchemaType:
        instance = await self.repository.get_by_id(id)
        if not instance:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{self.model.__name__} not found"
            )

        update_data = data.model_dump(exclude_unset=True)
        updated_instance = await self.repository.update(instance, update_data)
        return self._to_response_schema(updated_instance)

    async def delete(self, id: int) -> Dict[str, str]:
        instance = await self.repository.get_by_id(id)
        if not instance:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{self.model.__name__} not found"
            )
        await self.repository.delete(instance)
        return {"detail": f"{self.model.__name__} deleted successfully"}

    async def get_list(
            self,
            filters: Optional[BaseFilter] = None,
            custom_filters: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        if filters is None:
            filters = BaseFilter()

        filter_dict = {}
        if filters.is_active is not None:
            filter_dict["is_active"] = filters.is_active

        if custom_filters:
            filter_dict.update(custom_filters)

        skip = (filters.page - 1) * filters.page_size
        instances = await self.repository.get_list(
            filters=filter_dict,
            skip=skip,
            limit=filters.page_size
        )
        total = await self.repository.get_total_count(filters=filter_dict)

        response_instances = [
            self._to_response_schema(instance) for instance in instances
        ]

        return {
            "data": response_instances,
            "pagination": {
                "page": filters.page,
                "page_size": filters.page_size,
                "total": total,
                "total_pages": (total + filters.page_size - 1) // filters.page_size
            }
        }

    def _to_response_schema(self, instance: ModelType) -> ResponseSchemaType:
        """Convert model instance to response schema"""
        # This should be implemented in child classes
        # or you can use a generic mapper
        raise NotImplementedError("This method must be implemented in child classes")