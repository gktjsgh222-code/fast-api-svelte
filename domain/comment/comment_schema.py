from datetime import datetime
from pydantic import BaseModel, field_validator
from domain.user.user_schema import User


class Comment(BaseModel):
    id : int
    content : str
    create_date : datetime
    user : User

class CommentCreate(BaseModel):
    content: str

    @field_validator('content')
    def not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('내용이 비어있습니다.')
        return v