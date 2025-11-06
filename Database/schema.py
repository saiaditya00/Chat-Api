from sqlalchemy import Boolean, Column, Integer, String, ForeignKey, DateTime, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime


from Database.database import Base


# ------------------ User Model ------------------
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    # Optional: password hash
    password_hash = Column(String)

    chats = relationship("Chat", secondary="chat_members", back_populates="members")
    messages_sent = relationship("Message", back_populates="sender")

# ------------------ Chat Model ------------------
class Chat(Base):
    __tablename__ = "chats"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)  # For group chats; optional
    is_group = Column(Boolean, default=False) 
    
    members = relationship("User", secondary="chat_members", back_populates="chats")
    messages = relationship("Message", back_populates="chat")

# ------------------ Chat Members ------------------
class ChatMember(Base):
    __tablename__ = "chat_members"
    chat_id = Column(Integer, ForeignKey("chats.id"), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)

    __table_args__ = (
        UniqueConstraint("chat_id", "user_id", name="uq_chat_user"),
    )



# ------------------ Message Model ------------------
class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(Integer, ForeignKey("chats.id"))
    sender_id = Column(Integer, ForeignKey("users.id"))
    
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="sent")  # sent, delivered, read

    chat = relationship("Chat", back_populates="messages")
    sender = relationship("User", back_populates="messages_sent")
