from fastapi import FastAPI, Depends, HTTPException, status, Request, Query
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Optional
from .database import Base, engine, get_db
from .models import User, Task
from .schemas import *
from .security import *
from .rate_limit import limit
from sqlalchemy.exc import IntegrityError

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Auth + Tasks API")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> User:
    payload = decode_token(token)
    username: Optional[str] = payload.get("sub")
    if username is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user

@app.post("/auth/register", response_model=Token, dependencies=[Depends(limit)])
def register(user: UserCreate, db: Session = Depends(get_db)):
    u = User(username=user.username, password_hash=hash_password(user.password))
    db.add(u)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Username already exists")
    token = create_access_token({"sub": u.username})
    return Token(access_token=token)

@app.post("/auth/login", response_model=Token, dependencies=[Depends(limit)])
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": user.username})
    return Token(access_token=token)

@app.post("/tasks", response_model=TaskOut, dependencies=[Depends(limit)])
def create_task(payload: TaskCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = Task(title=payload.title, owner_id=user.id)
    db.add(t); db.commit(); db.refresh(t)
    return t

@app.get("/tasks", response_model=PaginatedTasks, dependencies=[Depends(limit)])
def list_tasks(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    done: Optional[bool] = None,
    sort: str = "-created_at",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    q = db.query(Task).filter(Task.owner_id == user.id)
    if done is not None:
        q = q.filter(Task.done == done)
    if sort.startswith("-"):
        field = sort[1:]
        if field == "created_at":
            q = q.order_by(Task.created_at.desc())
    else:
        if sort == "created_at":
            q = q.order_by(Task.created_at.asc())
    total = q.count()
    items = q.offset((page-1)*size).limit(size).all()
    return PaginatedTasks(items=items, total=total, page=page, size=size)

@app.patch("/tasks/{task_id}", response_model=TaskOut, dependencies=[Depends(limit)])
def update_task(task_id: int, payload: TaskUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = db.query(Task).filter(Task.id == task_id, Task.owner_id == user.id).first()
    if not t: raise HTTPException(404, "Task not found")
    if payload.title is not None: t.title = payload.title
    if payload.done is not None: t.done = payload.done
    db.commit(); db.refresh(t); return t

@app.delete("/tasks/{task_id}", status_code=204, dependencies=[Depends(limit)])
def delete_task(task_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = db.query(Task).filter(Task.id == task_id, Task.owner_id == user.id).first()
    if not t: raise HTTPException(404, "Task not found")
    db.delete(t); db.commit()
    return
