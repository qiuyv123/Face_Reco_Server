from pydantic import BaseModel 
from typing import List,Optional

class UserBase(BaseModel):
    id:int
    name: str

class UserCreate(UserBase):
    id:int
    name:str
    face_vector: List[float]

class User(UserBase):
    id:int
    face_vector:str

class Config:
    from_attributes = True

class PassLocationBase(BaseModel):
    user_id:int
    user_name: str
    camera_id:int
    camera_location:str
    result:str

class PassLocationCreate(PassLocationBase):
    pass

class Config:
    from_attributes = True