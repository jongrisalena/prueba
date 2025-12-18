from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from app.models.token_blacklist import RevokedToken
from datetime import datetime, date


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique= True, index=True)
    email: str = Field(unique= True, index=True)
    hashed_password: str
    role: str = Field(default="user")
    messages: List["Message"] = Relationship(back_populates="owner")
    created_at: datetime = Field(default_factory=datetime.now)
    
class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    content: str
    owner_id: int = Field(foreign_key="user.id")
    owner: Optional[User] = Relationship(back_populates="messages")
