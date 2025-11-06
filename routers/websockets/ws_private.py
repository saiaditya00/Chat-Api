from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from Database.schema import Message, ChatMember
from Database.database import get_db
from datetime import datetime
from routers.auth.auth import  verify_ws_token


router = APIRouter(prefix="/ws", tags=["WebSocket"])

# store chat connections in memory
active_connections = {}  # {chat_id: [websocket1, websocket2]}


@router.websocket("/private/{chat_id}")
async def private_chat_ws(
    websocket: WebSocket,
    chat_id: int,
    db: Session = Depends(get_db)
):
    
    print("🟡 Incoming WS connection...")
    # ✅ authenticate (token must be ?token=<JWT>)
    token = websocket.query_params.get("token")
    print("🔹 Token from URL:", token)
    if not token:
        print("❌ No token provided, closing connection")
        await websocket.close()
        return

    try:
        
        current_user = verify_ws_token(token, db)
     
        print(current_user)
  # <– reuse your existing auth
    except:
        print("❌ Invalid token")
        await websocket.close(code=1008)  # policy violation
        return

    # ✅ ensure user is part of chat
    member = (
        db.query(ChatMember)
        .filter(ChatMember.chat_id == chat_id, ChatMember.user_id == current_user.id)
        .first()
    )
    print("👥 member:", member)
    if not member:
        await websocket.close()
        return

    await websocket.accept()

    # register socket in chat session
    active_connections.setdefault(chat_id, []).append(websocket)

    try:
        while True:
            data = await websocket.receive_json()
            content = data.get("content")

            # ✅ Save message to DB
            new_msg = Message(
                chat_id=chat_id,
                sender_id=current_user.id,
                content=content,
                timestamp=datetime.utcnow(),
                status="sent"
            )
            db.add(new_msg)
            db.commit()
            db.refresh(new_msg)

            response = {
                "id": new_msg.id,
                "chat_id": chat_id,
                "sender_id": current_user.id,
                "content": new_msg.content,
                "timestamp": new_msg.timestamp.isoformat(),
            }

            # ✅ Broadcast to both users in that chat
            for ws in active_connections[chat_id]:
                try:
                    await ws.send_json(response)
                except Exception:
                    active_connections[chat_id].remove(ws)

    except WebSocketDisconnect:
        active_connections[chat_id].remove(websocket)
