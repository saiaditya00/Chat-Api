from fastapi import APIRouter, Depends, HTTPException,status
from sqlalchemy.orm import Session
from Database import schema
from pydantic_models.model import  MessageRead,MessageCreate
from Database.schema import ChatMember, Message
from Database.database import get_db
from routers.auth.auth import get_current_user

router = APIRouter(prefix="/messages", tags=["Messages"])

@router.post("/", response_model=MessageRead)
def send_message(
    msg: MessageCreate,
    db: Session = Depends(get_db),
    current_user: schema.User = Depends(get_current_user)
    ):

    member = (
        db.query(ChatMember)
        .filter(ChatMember.chat_id == msg.chat_id, ChatMember.user_id == current_user.id)
        .first()
    )

    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this chat",
        )
    
    if not msg.content or msg.content.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty",
        )
    
    

    new_msg = Message(
        chat_id=msg.chat_id,
        sender_id=current_user.id,
        content=msg.content,
        status="sent"
    )
    db.add(new_msg)
    db.commit()
    db.refresh(new_msg)
    return new_msg



@router.get("/chat/{chat_id}", response_model=list[MessageRead])
def get_chat_messages(
    chat_id: int, 
    db: Session = Depends(get_db),
    current_user: schema.User = Depends(get_current_user),
    ):
    
    member = (
        db.query(ChatMember)
        .filter(ChatMember.chat_id == chat_id, ChatMember.user_id == current_user.id)
        .first()
    )

    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this chat",
        )
    
    messages = (
        db.query(Message)
        .filter(Message.chat_id == chat_id)
        .order_by(Message.timestamp.asc())
        .all()
    )
    return messages
