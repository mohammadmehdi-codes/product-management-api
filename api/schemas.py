from decimal import Decimal
from pydantic import BaseModel, Field, EmailStr 

class UserRegister(BaseModel):
    name : str = Field(min_length=3, max_length=100)
    email : EmailStr = Field(max_length=150)
    password : str = Field(min_length=8, max_length=128)

class UserLogin(BaseModel):
    email : EmailStr = Field(max_length=150)
    password : str

class UserUpdate(BaseModel):
    name : str = Field(min_length=3, max_length=100)

class ProductCreate(BaseModel):
    name : str = Field(min_length=3, max_length=150)
    description : str | None = None
    price : Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    quantity : int = Field(ge=0, default=0)
    category : str = Field(min_length=2, max_length=100)

class ProductUpdate(BaseModel):
    name : str = Field(min_length=3, max_length=150)
    description : str | None = None
    price : Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    quantity : int = Field(ge=0)
    category : str = Field(min_length=2, max_length=100)