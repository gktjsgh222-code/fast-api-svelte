import datetime

from pydantic import BaseModel, field_validator

from domain.answer.answer_schema import Answer
from domain.user.user_schema import User


class Free(BaseModel):
    id : int
    subject : str
    content : str
    create_date : datetime.datetime
    answers : list[Answer] = []
    user : User | None
    modify_date : datetime.datetime | None = None
    voter : list[User] = []
    view_count : int

class FreeCreate(BaseModel):
    subject : str
    content : str
    category_code : str

    @field_validator('subject', 'content')
    def not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('subject, content cannot be empty')
        return v

class FreeList(BaseModel):
    total : int = 0
    free_list : list[Free] = []

class FreeUpdate(BaseModel):
    free_id : int
    subject : str
    content : str

class FreeDelete(BaseModel):
    free_id : int

class FreeVote(BaseModel):
    free_id : int
