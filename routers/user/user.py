from fastapi import APIRouter,Depends, HTTPException,status
from Database import schema
from pydantic_models.model import UserCreate, UserRead
from sqlalchemy.orm import Session
from routers.auth.auth import get_current_user, get_password_hash
from Database.database import get_db

router = APIRouter(prefix="/users", tags=["users"])


@router.post('/', response_model=UserRead,status_code=status.HTTP_201_CREATED)
async def create_user(userCreate: UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(schema.User).filter(schema.User.username == userCreate.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    # Hash password before saving
    hashed_pw = get_password_hash(userCreate.password)

    new_user = schema.User(username=userCreate.username, password_hash=hashed_pw)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.get('/',response_model=list[UserRead])
def get_users(
    db: Session = Depends(get_db),
    current_user: schema.User = Depends(get_current_user)
    ):
    users = db.query(schema.User).all()
    return users




@router.get('/{user_id}',response_model=UserRead)
def get_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: schema.User = Depends(get_current_user)
    ):

    user = db.query(schema.User).filter(schema.User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

