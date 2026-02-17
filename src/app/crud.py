from sqlalchemy.orm import Session
import json # 👈 引入 JSON 工具，专门用来处理列表和字符串的转换
from . import models, schemas

def create_user(db: Session, user: schemas.UserCreate):
    vector_as_string = json.dumps(user.face_vector)

    db_user = models.User(name=user.name, face_vector=vector_as_string)
    
    # 这里的步骤是固定的“三板斧”：
    db.add(db_user)      # 1. 把新用户放到“传送带”上
    db.commit()          # 2. 也就是“确认下单”，这时候数据才真的存进文件里
    db.refresh(db_user)  # 3. 刷新一下，为了拿到数据库自动生成的 ID (比如 id=1)
    
    return db_user

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()



def create_pass_record(db: Session, record: schemas.PassLocationCreate):
    # 这里的 **record.dict() 是 Python 的解包语法
    # 它等同于：user_id=record.user_id, camera_id=record.camera_id ...
    db_record = models.Pass_Location(**record.dict())
    
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

def get_pass_records(db: Session, skip: int = 0, limit: int = 100):
    # 查询所有记录，支持分页（跳过前 skip 个，只拿 limit 个）
    return db.query(models.Pass_Location).offset(skip).limit(limit).all()
