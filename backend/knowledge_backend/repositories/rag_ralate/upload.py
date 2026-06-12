import asyncio
from pathlib import Path

from backend.knowledge_backend.repositories.rag_ralate.Document_Ingestion import Ingestion
from backend.knowledge_backend.utils.setting import settings


async def rag_uploda():
    total=0
    integer=Ingestion()
    dir=Path(settings.CRAWL_OUTPUT_DIR)
    for file in dir.iterdir():
        if file.is_file() and file.suffix==".md":
            total+=await integer.load_documents(str(file))
    print(f"上传成功,共{total}条数据")

