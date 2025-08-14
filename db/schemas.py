from pydantic import BaseModel


class AuthorBase(BaseModel):
    name: str
    bio: str
    pages: int
    class Config:
        from_attributes = True

class BookBase(BaseModel):
    id:int
    title: str
    author: str
    pages: int

    class Config:
        from_attributes = True