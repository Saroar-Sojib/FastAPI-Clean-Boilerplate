from typing import TypeVar, Type, Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from sqlalchemy import func

ModelType = TypeVar("ModelType")


class BaseRepository:
    def __init__(self, model: Type[ModelType], db: AsyncSession):
        self.model = model
        self.db = db

    async def get_by_id(self, id: int) -> Optional[ModelType]:
        result = await self.db.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalars().first()

    async def get_by_field(self, field_name: str, value: Any) -> Optional[ModelType]:
        result = await self.db.execute(
            select(self.model).where(getattr(self.model, field_name) == value)
        )
        return result.scalars().first()

    async def get_by_two_fields(
            self,
            field1_name: str,
            field1_value: Any,
            field2_name: str,
            field2_value: Any) -> Optional[ModelType]:
        query = select(self.model).where(
            and_(
                getattr(self.model, field1_name) == field1_value,
                getattr(self.model, field2_name) == field2_value
            )
        )
        result = await self.db.execute(query)
        return result.scalars().first()

    async def create(self, data: Dict[str, Any]) -> ModelType:
        instance = self.model(**data)
        self.db.add(instance)
        await self.db.commit()
        await self.db.refresh(instance)
        return instance

    async def update(self, instance: ModelType, data: Dict[str, Any]) -> ModelType:
        for key, value in data.items():
            setattr(instance, key, value)
        await self.db.commit()
        await self.db.refresh(instance)
        return instance

    async def delete(self, instance: ModelType):
        await self.db.delete(instance)
        await self.db.commit()

    async def get_list(
            self,
            filters: Dict[str, Any] = None,
            skip: int = 0,
            limit: int = 10,
            order_by: str = "id"
    ):
        query = select(self.model)

        if filters:
            for key, value in filters.items():
                if value is not None:
                    query = query.where(getattr(self.model, key) == value)

        query = query.order_by(getattr(self.model, order_by)).offset(skip).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_total_count(self, filters: Dict[str, Any] = None) -> int:
        query = select(func.count()).select_from(self.model)

        if filters:
            for key, value in filters.items():
                if value is not None:
                    query = query.where(getattr(self.model, key) == value)

        result = await self.db.execute(query)
        return result.scalar()