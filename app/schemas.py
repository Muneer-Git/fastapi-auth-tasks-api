from pydantic import BaseModel, Field
from typing import Optional, List

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=4, max_length=128)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1)

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1)
    done: Optional[bool] = None

class TaskOut(BaseModel):
    id: int
    title: str
    done: bool
    class Config:
        orm_mode = True

class PaginatedTasks(BaseModel):
    items: List[TaskOut]
    total: int
    page: int
    size: int
