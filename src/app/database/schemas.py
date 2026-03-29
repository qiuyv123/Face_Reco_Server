from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Any
from datetime import datetime

class UserBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    user_id: int = Field(..., description="用户 ID")
    name: str = Field(..., description="用户名")

class User(UserBase):
    # 继承父类的 model_config，无需重复定义，除非要修改
    face_vector: List[float] = Field(..., description="人脸特征向量")
    upload_time: Optional[datetime] = Field(None, description="上传时间")
    


class UserCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    user_id: int = Field(..., description="用户 ID")
    name: str = Field(..., description="用户名")
    face_vector: List[float] = Field(..., description="人脸特征向量")
    upload_time: Optional[datetime] = Field(None, description="上传时间")



class PassLocationBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    user_id: int = Field(..., description="用户 ID")
    user_name: str = Field(..., description="用户名")
    camera_id: int = Field(..., description="摄像头 ID")
    camera_location: str = Field(..., description="摄像头位置")
    result: str = Field(..., description="通行结果")

class PassLocationCreate(PassLocationBase):
    pass

class PassLocation(PassLocationBase):
    id: int = Field(..., description="记录 ID")
    timestamp: Optional[datetime] = Field(None, description="通行时间")
