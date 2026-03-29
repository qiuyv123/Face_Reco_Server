import os
import sys
from contextlib import asynccontextmanager
from typing import List, Optional

import numpy as np
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .FAISS.faiss import FaceVectorIndex, load_all_vectors_to_index
from .database import crud, database, models, schemas

src_dir = os.path.join(os.path.dirname(__file__), "..")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from app.auth import create_access_token, get_current_user, verify_admin
from app.config import (
    CORS_ALLOW_CREDENTIALS,
    CORS_ALLOW_ORIGINS,
    DEBUG,
    FRONTEND_DIR,
    validate_production_config,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    validate_production_config()
    models.Base.metadata.create_all(bind=database.engine)

    db = database.SessionLocal()
    try:
        print("Loading FAISS Index from database...")
        loaded_index = load_all_vectors_to_index(db)
        app.state.face_index = loaded_index or FaceVectorIndex(dimension=512)
        print("FAISS Index loaded successfully.")
    except Exception as exc:
        print(f"Failed to load FAISS index: {exc}")
        app.state.face_index = FaceVectorIndex(dimension=512)
    finally:
        db.close()

    yield


models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(lifespan=lifespan, debug=DEBUG)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ALLOW_ORIGINS,
    allow_credentials=CORS_ALLOW_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="frontend")


def get_face_index(request: Request) -> FaceVectorIndex:
    return request.app.state.face_index


@app.get("/")
def root():
    return FileResponse(str(FRONTEND_DIR / "index.html"))


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str


security = HTTPBearer()


@app.post("/api/login", response_model=LoginResponse)
def login(login_request: LoginRequest):
    if not verify_admin(login_request.username, login_request.password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    access_token = create_access_token(data={"sub": login_request.username})
    return LoginResponse(access_token=access_token, username=login_request.username)


@app.get("/api/me")
def get_me(current_user: str = Depends(get_current_user)):
    return {"username": current_user}


def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/healthz")
def healthcheck():
    return {"status": "ok"}


@app.post("/users/", response_model=schemas.User)
def create_user(
    user: schemas.UserCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    existing_user = crud.get_user_by_id(db, user_id=user.user_id)
    if existing_user:
        raise HTTPException(status_code=400, detail="User ID already exists")

    get_face_index(request).add_vectors(
        np.array([user.face_vector], dtype=np.float32),
        [user.user_id],
    )
    return crud.create_user(db=db, user=user)


@app.get("/users/{user_id}", response_model=schemas.User)
def read_user_by_id(user_id: int, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_id(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@app.get("/users/name/{name}", response_model=schemas.User)
def read_user_by_name(name: str, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_name(db, name=name)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@app.get("/users/", response_model=List[schemas.User])
def read_all_users(
    skip: int = Query(0, description="跳过前 N 条记录"),
    limit: int = Query(100, description="返回记录数，最大 100"),
    db: Session = Depends(get_db),
):
    return crud.get_all_users(db, skip=skip, limit=limit)


@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    success = crud.delete_user(db, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}


@app.put("/users/{user_id}", response_model=schemas.User)
def update_user(
    user_id: int,
    name: Optional[str] = Query(None, description="新用户名"),
    face_vector: Optional[str] = Query(None, description="新特征向量 JSON"),
    db: Session = Depends(get_db),
):
    vector_list = None
    if face_vector:
        try:
            import json

            vector_list = json.loads(face_vector)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid feature vector format")

    updated_user = crud.update_user(db, user_id=user_id, name=name, face_vector=vector_list)
    if updated_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return updated_user


@app.post("/check", response_model=schemas.User)
def check_face(
    user: schemas.UserCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    results = get_face_index(request).search(user.face_vector, top_k=1)
    if not results:
        raise HTTPException(status_code=405, detail="Face not recognized")

    best_match_id = results[0]["db_id"]
    db_user = crud.get_user_by_id(db, user_id=best_match_id)

    if not db_user:
        raise HTTPException(status_code=406, detail="User found in index but missing in database")

    return db_user


@app.post("/pass_records/", response_model=schemas.PassLocation)
def create_pass_record(record: schemas.PassLocationCreate, db: Session = Depends(get_db)):
    return crud.create_pass_record(db=db, record=record)


@app.get("/pass_records/", response_model=List[schemas.PassLocation])
def read_pass_records(
    skip: int = Query(0, description="跳过前 N 条记录"),
    limit: int = Query(100, description="返回记录数，最大 100"),
    db: Session = Depends(get_db),
):
    return crud.get_pass_records(db, skip=skip, limit=limit)
