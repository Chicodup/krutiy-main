from dbm.ndbm import library
from http.client import HTTPException
from typing_extensions import Annotated
from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from db import models, schemas
import db
from db.database import SessionLocal, engine
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
# створення таблиць
models.Base.metadata.create_all(bind=engine)
SECRET_KEY = "19109197bd5e7c289b92b2b355083ea26c71dee2085ceccc19308a7291b2ea06"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30




# підключення до БД
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

app = FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.post("/token")
async def token_create(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user_data = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user_data:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    
    global user
    user = User(**user_data)
    
    return {"access_token": user.username, "token_type": "bearer"}

@app.post("/add_book", response_model=schemas.BookBase)
def add_book(
    author: str = Query(..., min_length=4, max_length=1999, title="Author's name"),
    title: str = Query(..., min_length=1, max_length=1999, title="Book title"),
    pages: int = Query(..., gt=10, title="Number of pages"),
    db: Session = Depends(get_db)
):
    book = models.Book(title=title, author=author, pages=pages)
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@app.get("/all_books", response_model=list[schemas.BookBase])
def get_all_books(db: Session = Depends(get_db)):
    books = db.query(models.Book).all()
    return books


@app.get("/author/{author_name}", response_model=list[schemas.BookBase])
async def get_books_by_author(author_name: str, db: Session = Depends(get_db)):
    author = db.query(db.Author).filter(name = author_name).first()
    if author:
        books = db.query(models.Book).filter_by(author_id = author.id).all()
        return {author_name: books}
    else:
        return {"message": "Author not found"}
