from pydantic import BaseModel, Field

from app.schemas.common import ORMBaseModel


class CategoryCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    description: str | None = Field(default=None, max_length=255)
    sort_order: int = 0


class CategoryUpdateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    description: str | None = Field(default=None, max_length=255)
    sort_order: int = 0


class CategoryOut(ORMBaseModel):
    id: int
    name: str
    description: str | None
    sort_order: int
