import datetime

from pydantic import BaseModel, field_validator, EmailStr
from pydantic_core.core_schema import FieldValidationInfo


class UserCreate(BaseModel):
    username : str
    password1 : str
    password2 : str
    email : EmailStr

    @field_validator("username","password1", "password2", "email")
    def not_empty(cls, value):
        if not value or not value.strip():
            raise ValueError("cannot be empty")
        return value

    @field_validator("password2")
    def passwords_match(cls, value, info : FieldValidationInfo):
        if "password1" in info.data and value != info.data["password1"]:
            raise ValueError("password mismatch")
        return value

class Token(BaseModel):
    access_token : str
    token_type : str
    username : str

class User(BaseModel):
    id : int
    username : str
    email : str
