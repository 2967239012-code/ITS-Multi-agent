from typing import Optional

from pydantic import BaseModel


class UserContext(BaseModel):
    """
    用户上下文
    """
    user_id: str
    session_id: Optional[ str]

class ChatRequest(BaseModel):
    """
    聊天请求
    """
    query: str
    context:UserContext
    flag:bool=True

class UserSessionRequest(BaseModel):
    """
    查询历史会话
    """
    user_id: str
    session_id: str

