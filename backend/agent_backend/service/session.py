import asyncio

import pymysql
from langgraph.checkpoint.mysql.pymysql import PyMySQLSaver
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.agent_backend.model.servation import UserSession, ChatHistory
from backend.agent_backend.utils.database import get_db

connection=pymysql.connect(
    host="localhost",
    user="root",
    password="123456",
    database="langchain",
    charset="utf8mb4"
)
#初始化checkpointer
checkpointer=PyMySQLSaver(connection)
#自动建表
checkpointer.setup()
class SessionService:
    """
    会话业务管理服务器
    主要负责用户历史会话的管理，包括：
    1. 准备加载历史会话
    2.获取历史会话
    3. 保存历史会话
    4. 查询历史会话
    """
    async def prepare_history(self,user_id,session_id,db: AsyncSession):
        """
        准备历史会话：加载历史会话
        调用的时候：发送请求给llm之前
        :param user_id: 用户id
        :param session_id:：会话id
        :return:
        """
        #1.加载历史会话
        # 1.加载历史会话
        session_id = session_id if session_id else "default_session"
        try:
            smrt = select(ChatHistory).where(ChatHistory.user_id == user_id,
                                             ChatHistory.session_id == session_id).order_by(
                ChatHistory.created_at)
            result = await db.execute(smrt)
            all_news = result.scalars().all()
            if all_news is None:
                return [{"role": "system", "content": "没有历史会话，请重新开始会话。"}]
            return [{"role": item.role, "content": item.content} for item in all_news]
        except Exception as e:
            logger.info(f"[获取历史会话失败]: {e}")
            return [{"role": "system", "content": "获取历史会话失败，请重新开始会话。"}]

    async def save_history(self,user_id,session_id,role,content,db: AsyncSession):
        """
        保存历史会话
        :param user_id: 用户id
        :param session_id:：会话id
        :param role: 角色
        :param content: 内容
        :return:
        """
        # 1.保存历史会话
        session_id = session_id if session_id else "default_session"
        try:
            db.add(ChatHistory(user_id=user_id, session_id=session_id, role=role, content=content))
            smrt=select(UserSession).where(UserSession.user_id==user_id,UserSession.session_id==session_id)
            result=await db.execute(smrt)
            if result.scalars().first() is None:
                db.add(UserSession(user_id=user_id, session_id=session_id, thread_id=f"user_{user_id}_session_{session_id}"))
            await db.commit()
        except Exception as e:
            logger.info(f"[保存历史会话失败]: {e}")

    async def count_history(self, user_id, session_id, db):
        """计算历史消息条数"""
        smrt=select(ChatHistory).where(ChatHistory.user_id==user_id, ChatHistory.session_id==session_id).order_by(ChatHistory.created_at.desc())
        result=await db.execute(smrt)
        return len(result.scalars().all())

    async def get_all_user_sessions(self, user_id, db: AsyncSession):
        """获取用户的所有会话列表"""
        smrt = select(UserSession).where(UserSession.user_id == user_id).order_by(UserSession.created_at.desc())
        result = await db.execute(smrt)
        return result.scalars().all()



