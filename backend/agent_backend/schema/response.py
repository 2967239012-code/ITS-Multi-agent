from pydantic import BaseModel,Field


class chartRes_session(BaseModel):
    session_id: str
    create_time: str
    memory:list[ dict]
    total_messages: int

class ChatResponse(BaseModel):
    """
    聊天响应
    """
    success: bool= True
    sessions: list[chartRes_session]
