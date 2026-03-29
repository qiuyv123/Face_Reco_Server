from sqlalchemy.orm import Session
import json
from datetime import datetime
from app.database import schemas
from app.database import models

def create_user(db: Session, user: schemas.UserCreate):
    # 将特征向量列表转换为JSON字符串
    vector_as_string = json.dumps(user.face_vector)
    
    upload_time = datetime.now()
    
    # 再根据传入值覆盖
    if user.upload_time is not None:
        if isinstance(user.upload_time, (int, float)):
            # 时间戳 → datetime
            upload_time = datetime.fromtimestamp(user.upload_time)
        elif isinstance(user.upload_time, datetime):
            # 已经是 datetime，直接使用
            upload_time = user.upload_time
        
    
    # 创建用户对象，注意：数据库中的id字段是主键，自动生成
    # 但客户端传入的user_id需要映射到id字段
    db_user = models.User(
        user_id=user.user_id,
        name=user.name,
        face_vector=vector_as_string,
        upload_time=user.upload_time
    )
    
    if isinstance(db_user.face_vector, str):
        db_user.face_vector = json.loads(db_user.face_vector)
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
  
    return db_user

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.user_id == user_id).first()

def get_user_by_name(db: Session, name: str):
    return db.query(models.User).filter(models.User.name == name).first()

def get_all_users(db: Session, skip: int = 0, limit: int = 100):
    usrs = db.query(models.User).offset(skip).limit(limit).all()
    for user in usrs:
        if isinstance(user.face_vector, str):
            import json
            user.face_vector = json.loads(user.face_vector)
    return usrs

def delete_user(db: Session, user_id: int):
    db_user = db.query(models.User).filter(models.User.user_id == user_id).first()
    if db_user:
        db.delete(db_user)
        db.commit()
       
        return True
        
    return False

def update_user(db: Session, user_id: int, name: str = None, face_vector: list = None):
    db_user = db.query(models.User).filter(models.User.user_id == user_id).first()
    if not db_user:
        return None
    
    if name is not None:
        db_user.name = name
    if face_vector is not None:
        db_user.face_vector = json.dumps(face_vector)
    
    db.commit()
    db.refresh(db_user)

    return db_user

def create_pass_record(db: Session, record: schemas.PassLocationCreate):
    db_record = models.Pass_Location(**record.dict())
    
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

def get_pass_records(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Pass_Location).offset(skip).limit(limit).all()
