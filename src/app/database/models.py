from sqlalchemy import Column, Integer, String, JSON, ForeignKey, DateTime
from sqlalchemy.sql import func
from .database import Base


class User(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    face_vector = Column(JSON)  # 人脸特征向量（存储为JSON字符串）
    upload_time = Column(DateTime, default=func.now())  # 上传时间戳

class Pass_Location(Base):
    __tablename__ = "passlocation"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    user_name = Column(String, ForeignKey("users.name"))
    camera_id = Column(Integer)  # 摄像头 id
    camera_location = Column(String)  # 摄像头位置
    result = Column(String)  # 通行结果
    timestamp = Column(DateTime, default=func.now())
