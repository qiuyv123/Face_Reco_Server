from sqlalchemy import Column,Integer,String,Text,ForeignKey
from database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer,primary_key=True,index = True)
    name = Column(String,index=True)
    face_vector = Column(Text) #人脸特征向量

class Pass_Location(Base):
    __tablename__ = "passlocation"
    user_id = Column(Integer,ForeignKey("users.id"))
    user_name = Column(String,ForeignKey("users.name"))
    camera_id = Column(Integer) #摄像头id
    camera_location = Column(String) #摄像头位置
    result = Column(String) #通行结果
