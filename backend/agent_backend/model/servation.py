import enum
import uuid
from datetime import datetime

from sqlalchemy import String, Numeric, Date, Integer, Text, Enum
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
     created_at: Mapped[datetime] = mapped_column(default=datetime.now, comment="创建时间")

class RoleEnum(str, enum.Enum):
    user = "user"
    assistant = "assistant"

class UserSession(Base):
    """
    用户会话表
    """
    __tablename__ = "user_session"
    id: Mapped[int] = mapped_column(Integer, primary_key=True,  autoincrement=True, comment="主键ID")
    user_id: Mapped[str] = mapped_column(String(255), nullable=False, comment="用户ID")
    session_id: Mapped[str] = mapped_column(String(255), nullable=False, comment="会话ID")
    thread_id: Mapped[str] = mapped_column(String(255),  nullable=False, comment="线程ID")

class ChatHistory(Base):
    __tablename__ = "chat_history"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    user_id: Mapped[str] = mapped_column(String(255), nullable=False, comment="用户ID")
    session_id: Mapped[str] = mapped_column(String(255), nullable=False, comment="会话ID")
    role: Mapped[RoleEnum] = mapped_column(Enum(RoleEnum), nullable=False, comment="角色")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="消息内容")