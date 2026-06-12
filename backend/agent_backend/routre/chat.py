from fastapi import APIRouter, Depends
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import StreamingResponse, JSONResponse
from backend.agent_backend.schema.request import ChatRequest, UserSessionRequest
from backend.agent_backend.schema.response import ChatResponse
from backend.agent_backend.service.agent_chart import chat_ai_stream, select_history_messages, select_all_user_sessions, get_ai_response
from backend.agent_backend.utils.database import get_db

router=APIRouter()
@router.post("/api/chat")
async def query(query: ChatRequest,db:AsyncSession=Depends(get_db)):
    user_id=query.context.user_id
    session_id=query.context.session_id
    user_query=query.query
    logger.info(f"[用户提问]: {user_query}, session_id: {session_id}, user_id: {user_id}")
    return StreamingResponse(
        chat_ai_stream(query,db,query.flag),
        media_type="text/plain",
    )


@router.post("/api/user_sessions")
async def select_history(user:UserSessionRequest,db: AsyncSession=Depends(get_db)):
    """
    查询历史记录
    """
    if user.session_id:
        result = await select_history_messages(user.user_id, user.session_id, db)
        return ChatResponse(success=True, sessions=[result])
    else:
        sessions = await select_all_user_sessions(user.user_id, db)
        return ChatResponse(success=True, sessions=sessions)
