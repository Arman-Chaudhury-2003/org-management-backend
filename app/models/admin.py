from pydantic import BaseModel, Field, EmailStr

###admin er jonno eta use
class AdminLoginIn(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=72)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
