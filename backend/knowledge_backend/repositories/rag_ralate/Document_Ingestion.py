import os

from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores.utils import filter_complex_metadata
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.knowledge_backend.repositories.vector_store import ChromaKbStore
from backend.knowledge_backend.utils.markdown import Markdown


class Ingestion:
    def __init__(self):
        self.vector_store=ChromaKbStore()
        #单个文档切片最大 1500 个字符,相邻两个切片首尾重叠 200 字符
        self.document_spliter=RecursiveCharacterTextSplitter(
            chunk_size=1500,
            chunk_overlap=200,
            separators=["\n##","\n**","\n\n", "\n", " ", ""]
        )
    #加载文档
    async def load_documents(self, file_path):
        #加载，切割，存储
        #1.根据文件路径加载文档列表（markdown）
        text_loder = TextLoader(file_path, encoding="utf-8")
        documents = text_loder.load()
        #提取标题：取第一个 ## 标题，否则用文件名
        title = self._extract_title(documents, file_path)
        #评估文本长度，超过1500字符才切分
        text_len = len(documents[0].page_content) if documents else 0
        if text_len > 1500:
            chunks = self.document_spliter.split_documents(documents)
        else:
            chunks = documents
        #元数据校验(过滤不被向量库支持的数据)
        clean_chunks = filter_complex_metadata(chunks)
        #清洗（page_content里面的空格）,d代表列表里每一条文本切片。
        clean_chunks = [d for d in clean_chunks if d.page_content.strip()]
        #为每个切片拼接上下文来源
        prefix = f"上下文来源：{title}"
        for chunk in clean_chunks:
            chunk.page_content = f"{prefix}\n{chunk.page_content}"
            chunk.metadata["title"]=await Markdown.get_title(file_path)
        total = await self.vector_store.add_data(clean_chunks)
        return total

    def _extract_title(self, documents, file_path):
        """取第一个 ## 标题，否则用文件名（不含扩展名）"""
        if documents:
            for line in documents[0].page_content.splitlines():
                stripped = line.strip()
                if stripped.startswith("## ") and not stripped.startswith("### "):
                    return stripped[3:].strip()
        return os.path.splitext(os.path.basename(file_path))[0]



