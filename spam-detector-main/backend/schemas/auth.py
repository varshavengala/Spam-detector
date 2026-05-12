from pydantic import BaseModel, EmailStr
from typing import Optional

class UserSignup(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    organization: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    message: str
    email: str
    full_name: str
    success: bool
    token: Optional[str] = None
