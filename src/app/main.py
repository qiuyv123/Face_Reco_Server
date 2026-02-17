from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from . import crud, models, schemas, database

# 1. 创建数据库表
# 这一行代码非常霸道，它会去检查 models.py，如果发现数据库里没有这些表，它就自动建表。
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()

# 2. 数据库依赖项 (Dependency)
# 这是一个只要死记硬背的固定写法。
# 它的作用是：每个请求进来时，建立一个数据库连接；请求结束时，自动关闭连接。
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# =======================
# 3. 定义接口 (API Endpoints)
# =======================

# 接口A：注册用户
@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    return crud.create_user(db=db, user=user)

# 接口B：查询某个用户
@app.get("/users/{user_id}", response_model=schemas.User)
def read_user(user_id: int, db: Session = Depends(get_db)):
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

# 接口C：上传通行记录
@app.post("/pass_records/", response_model=schemas.PassLocation)
def create_pass_record(record: schemas.PassLocationCreate, db: Session = Depends(get_db)):
    return crud.create_pass_record(db=db, record=record)

# 接口D：查看所有通行记录
@app.get("/pass_records/", response_model=List[schemas.PassLocation])
def read_pass_records(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_pass_records(db, skip=skip, limit=limit)
