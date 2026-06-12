from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

DATABASE_URL="mysql+aiomysql://root:123456@localhost:3306/its_moreagent?charset=utf8mb4"
#创建异步引擎
engine = create_async_engine(DATABASE_URL, echo=True)
#创建异步会话工厂
async_session = async_sessionmaker(engine, expire_on_commit=False)
#依赖项，用于获取数据库会话
async def get_db():
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except:
            await session.rollback()
            raise
        finally:
            await session.close()

