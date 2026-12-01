from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

# bcrypt solo procesa los primeros 72 bytes de la contraseña
BCRYPT_MAX_BYTES = 72


class UserCredentials(BaseModel):

    email: EmailStr
    password: str = Field(min_length=8, max_length=BCRYPT_MAX_BYTES)

    @field_validator('password')
    @classmethod
    def validate_password_bytes(cls, value: str) -> str:
        if len(value.encode('utf-8')) > BCRYPT_MAX_BYTES:
            raise ValueError('La contraseña no puede superar los 72 bytes')
        return value


class UserCreate(UserCredentials):
    pass


class UserLogin(UserCredentials):
    pass


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str
    created_at: datetime


class TokenRead(BaseModel):

    access_token: str
    token_type: str = 'bearer'
