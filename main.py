
from fastapi import Depends, FastAPI
from pydantic import BaseModel
from sqlalchemy.orm import Session
from Database.database import Base, SessionLocal,engine
from pydantic_models.model import MessageRead
from pydantic_models.model import MessageCreate
from Database.schema import Message
from routers.user import user
from routers.chat import chat
from routers.messages import message
from fastapi.middleware.cors import CORSMiddleware
from routers.auth import auth



Base.metadata.create_all(bind=engine)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or specify your app’s IP/domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


from routers.websockets.ws_private import router as ws_private_router


app.include_router(user.router)
app.include_router(chat.router)
app.include_router(message.router)
app.include_router(auth.router)
app.include_router(ws_private_router)

    




@app.get('/')
async def root():
    return {'message': 'Hello World'}










