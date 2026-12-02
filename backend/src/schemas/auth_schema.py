from pydantic import BaseModel, EmailStr, Field


class LoginSchema(BaseModel):
    email: EmailStr
    password: str


class RefreshSchema(BaseModel):
    refresh_token: str | None = Field(default=None, min_length=20)  # si falta, se usa la cookie keepsy_refresh


class CambiarPasswordSchema(BaseModel):
    actual: str
    nueva: str = Field(min_length=8, max_length=72)


class BorrarCuentaSchema(BaseModel):
    password: str


class RecuperarSchema(BaseModel):
    email: EmailStr


class RestablecerSchema(BaseModel):
    token: str = Field(min_length=20, max_length=200)
    nueva: str = Field(min_length=8, max_length=72)
