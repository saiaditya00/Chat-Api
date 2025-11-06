from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# ------------------ User ------------------
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class UserRead(UserBase):
    id: int
    class Config:
        orm_mode = True

# ------------------ Message ------------------
class MessageBase(BaseModel):
    content: str

class MessageCreate(MessageBase):
    chat_id: int
    

class MessageRead(MessageBase):
    id: int
    chat_id: int
    sender_id: int
    timestamp: datetime
    status: str
    class Config:
        orm_mode = True

# ------------------ Chat ------------------
class ChatBase(BaseModel):
    name: Optional[str] = None

class ChatCreate(ChatBase):
    member_ids: List[int]  # IDs of users in this chat

class ChatRead(ChatBase):
    id: int
    members: List[UserRead]
    class Config:
        orm_mode = True
