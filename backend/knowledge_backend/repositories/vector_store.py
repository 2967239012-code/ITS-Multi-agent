import os

import chromadb
from dotenv import load_dotenv
from langchain_chroma import Chroma
from openai import OpenAI

load_dotenv()
class QwenEmbedding:
    def __init__(self):
        self.client=OpenAI(
            api_key=os.getenv("DASHSCOPE_API_KEY"),
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
        )
    #批量文档向量化：接收文本列表，批量生成多个文本向量（存入知识库用）
    def embed_documents(self,texts):
        embeds=[]
        for text in texts:
            res=self.client.embeddings.create(
                input=text,
                model="text-embedding-v4"
            )
            #提取返回结果里的浮点向量数组
            vec=res.data[0].embedding
            embeds.append(vec)
        return embeds
    #查询向量化：单个问句生成向量（检索知识库用）
    def embed_query(self,text):
        res=self.client.embeddings.create(
            input=text,
            model="text-embedding-v4"
        )
        vec=res.data[0].embedding
        return vec



class ChromaKbStore:
    def __init__(self):
        self.embedding = QwenEmbedding()
        # 初始化云端客户端
        api_key = os.getenv("CHROMA_API_KEY")
        print(f"[ChromaKB] 初始化 ChromaDB Cloud 客户端...")
        self.client = chromadb.CloudClient(
            api_key=api_key,
            tenant='16638435-8f9b-44de-b4ff-e8274b4c228d',
            database='chroma_kb'
        )
        # 绑定向量库
        self.vector_store = Chroma(
            client=self.client,
            embedding_function=self.embedding,
            collection_name="chroma_kb"
        )
        print(f"[ChromaKB] 集合 'chroma_kb' 绑定完成，当前文档数: {self.vector_store._collection.count()}")

    async def add_data(self, documents, batch: int = 16):
        """
        documents: List[Document] 对象列表
        batch: 单次入库批次大小
        return: 成功入库总条数
        """
        if not documents:
            return 0
        total=0
        for i in range(0, len(documents), batch):
            slice_text = documents[i:i + batch]
            try:
                # 同步add_documents → 异步aadd_documents，必须加await
                await self.vector_store.aadd_documents(slice_text)
                total += len(slice_text)
            except Exception as e:
                raise
        return total

    async def embedding_query(self, text):
        """
        对单个问句向量化
        return:list[]
        """
        return self.embedding.embed_query(text)

    async def embedding_documents(self, texts):
        """
        对字符串列表向量化
        return:List[list[]],二维列表
        """
        return self.embedding.embed_documents(texts)

    async def serch_first(self,query:str,k: int=3):
        # 基于模型检索
        try:
            # 返回带分数的文档列表
            list=[]
            res =  self.vector_store.similarity_search_with_score(query,k)
            for doc,scorein in res:
                list.append(doc)
            # 提取content属性
            return list
        except Exception as e:
            print(e)


