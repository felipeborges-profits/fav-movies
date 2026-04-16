from datetime import datetime

from pydantic import BaseModel, Field


class MovieBase(BaseModel):
    title: str = Field(min_length=1)
    director: str = Field(min_length=1)
    release_year: int


class MovieCreate(MovieBase):
    pass


class MovieRead(MovieBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}
