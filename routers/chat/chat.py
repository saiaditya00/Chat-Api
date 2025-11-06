from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from Database import schema
from Database.database import get_db
from Database.schema import Chat,ChatMember,User

from pydantic_models.model import ChatCreate,ChatRead
from routers.auth.auth import get_current_user
from sqlalchemy import func



router = APIRouter(prefix="/chats", tags=["chats"])

# @router.post('/')
# def create_chat(
#     chat:ChatCreate,
#     db:Session=Depends(get_db),
#     current_user: schema.User = Depends( get_current_user)
#     ):

#     new_chat = Chat(name=chat.name)
#     db.add(new_chat)
#     db.commit()
#     db.refresh(new_chat)

#     db.add(ChatMember(chat_id=new_chat.id, user_id=current_user.id))

#     for user_id in chat.member_ids:
#          if user_id != current_user.id:  # avoid duplicates
#             db.add(ChatMember(chat_id=new_chat.id, user_id=user_id))
#     db.commit()

#     db.refresh(new_chat)
#     return new_chat


# @router.get("/", response_model=list[ChatRead])
# def get_user_chats(user_id: int, db: Session = Depends(get_db)):
#     user = db.query(User).filter(User.id == user_id).first()
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
#     return user.chats



@router.get("/me", response_model=list[ChatRead])
def get_my_chats(
    db: Session = Depends(get_db),
    current_user: schema.User = Depends(get_current_user),
):
    """
    Return all chats that the logged-in user is part of.
    """

    chats = (
        db.query(Chat)
        .join(ChatMember)
        .filter(ChatMember.user_id == current_user.id)
        .all()
    )

    
    for chat in chats:
        if not chat.is_group:
            # get the other participant
            other_user = next(
                (member for member in chat.members if member.id != current_user.id),
                None
            )
            chat.name = other_user.username if other_user else "Unknown"

    return chats




@router.post("/", response_model=ChatRead)
def create_chat(
    chat: ChatCreate,
    db: Session = Depends(get_db),
    current_user: schema.User = Depends(get_current_user),
):
    # Members must include at least 1 other user
    if not chat.member_ids:
        raise HTTPException(status_code=400, detail="Chat must include at least one member.")

    # For private chat → must be exactly 1 other user
    if len(chat.member_ids) == 1:
        other_user_id = chat.member_ids[0]

        # Prevent duplicate private chat
        existing_chat = (
            db.query(Chat)
            .join(ChatMember)
            .filter(Chat.is_group == False)
            .filter(ChatMember.user_id.in_([current_user.id, other_user_id]))
            .group_by(Chat.id)
            .having(func.count(ChatMember.user_id) == 2)
            .first()
        )

        if existing_chat:
            return existing_chat

        new_chat = Chat(is_group=False, name=None)
    else:
        # Group chat → requires is_group and chat name
        new_chat = Chat(
            is_group=True,
            name=chat.name or "Group chat"
        )

    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)

    # Add creator to chat
    db.add(ChatMember(chat_id=new_chat.id, user_id=current_user.id))

    # Add other members
    for user_id in chat.member_ids:
        if user_id != current_user.id:
            db.add(ChatMember(chat_id=new_chat.id, user_id=user_id))

    db.commit()
    db.refresh(new_chat)

    return new_chat
