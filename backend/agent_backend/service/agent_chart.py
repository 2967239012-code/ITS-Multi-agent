from datetime import datetime

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from backend.agent_backend.multi_agent.main_agent import mainAgent
from backend.agent_backend.schema.request import ChatRequest
from backend.agent_backend.schema.response import chartRes_session
from backend.agent_backend.service.session import SessionService


async def chat_ai_stream(user_message:ChatRequest,db: AsyncSession,need_retry=True):
    try:
        user_id=user_message.context.user_id
        session_id=user_message.context.session_id
        query=user_message.query
        messages=await select_history_messages(user_id,session_id,db)
        messages=messages.memory
        a=""
        for message in messages:
            a+=f"{message['role']}: {message['content']}\n"
        all_messages=a+ query
        service=SessionService()
        await service.save_history(user_id,session_id,"user",query,db)
        thread_id=f"user_{user_id}_session_{session_id}"
        ai_content=""
        chunk_count = 0
        async for chunk in mainAgent.astream({"messages":[{"role":"user", "content":all_messages}]},
                                                 config={"configurable":{"thread_id":thread_id}},
                                                 stream_mode="messages"):
            chunk_count += 1
            # stream_mode="messages" 返回 (message, metadata) 元组
            if isinstance(chunk, tuple) and len(chunk) >= 1:
                msg = chunk[0]
                msg_type = getattr(msg, "type", "")
                # 跳过 ToolMessage（原始工具输出）和纯 tool_calls 消息
                if msg_type == "tool":
                    content = ""
                elif msg_type == "ai" and getattr(msg, "tool_calls", None):
                    content = ""
                elif hasattr(msg, "content"):
                    content = msg.content
                else:
                    content = ""
            elif hasattr(chunk, "content"):
                content = chunk.content
            elif isinstance(chunk, dict):
                if "messages" in chunk:
                    content = chunk["messages"][-1].content
                else:
                    found = False
                    for node_output in chunk.values():
                        if isinstance(node_output, dict) and "messages" in node_output:
                            msg = node_output["messages"][-1]
                            content = msg.content if hasattr(msg, "content") else str(msg)
                            found = True
                            break
                    if not found:
                        content = str(chunk)
            else:
                content = str(chunk)
            if content:
                ai_content+=content
                yield content
        logger.info(f"[流式完成] 共收到{chunk_count}个chunk, 总内容长度: {len(ai_content)}")
        if ai_content.strip():
            await service.save_history(user_id,session_id,"assistant",ai_content,db)
        else:
            logger.warning("[流式完成] ai_content为空，不保存")
    except Exception as e:
        logger.error(f"[聊天异常]: {e}")
        text="抱歉，我出现了错误，请稍后再试。"
        for chunk in text:
            yield chunk
        if need_retry:
                retry_text = "正在尝试重试"
                for chunk in retry_text:
                    yield chunk
                # 递归调用，把重试标记设为 False，下次失败不再重试
                async for chunk in chat_ai_stream(user_message, db, need_retry=False):
                    yield chunk

#查询历史对话
async def select_all_user_sessions(user_id, db: AsyncSession):
    """获取用户所有会话列表"""
    logger.info(f"[查询用户所有会话]: {user_id}")
    service = SessionService()
    user_sessions = await service.get_all_user_sessions(user_id, db)
    if not user_sessions:
        return []
    session_list = []
    for us in user_sessions:
        sid = us.session_id
        result = await service.prepare_history(user_id, sid, db)
        count = await service.count_history(user_id, sid, db)
        session_list.append(chartRes_session(
            session_id=sid,
            create_time=str(us.created_at),
            memory=result,
            total_messages=count
        ))
    return session_list

async def select_history_messages(user_id, session_id, db: AsyncSession):
    """获取单个会话历史消息"""
    logger.info(f"[查询历史会话]: {user_id}")
    service = SessionService()
    result = await service.prepare_history(user_id, session_id, db)
    count = await service.count_history(user_id, session_id, db)
    return chartRes_session(
        session_id=session_id,
        create_time=str(datetime.now()),
        memory=result,
        total_messages=count
    )

async def get_ai_response(user_message:ChatRequest, db: AsyncSession) -> str:
    """收集完整AI回复，返回字符串（用于JSON响应调试）"""
    ai_content = ""
    async for chunk in chat_ai_stream(user_message, db):
        ai_content += chunk
    return ai_content





