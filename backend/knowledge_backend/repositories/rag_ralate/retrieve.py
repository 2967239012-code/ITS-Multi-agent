import re

import jieba
from langchain_community.utils.math import cosine_similarity
from langchain_core.documents import Document

from backend.knowledge_backend.repositories.rag_ralate.Document_Ingestion import Ingestion
from backend.knowledge_backend.repositories.vector_store import ChromaKbStore
from backend.knowledge_backend.utils.markdown import Markdown
from backend.knowledge_backend.utils.setting import settings


class Retrieve:
    def __init__(self):
        self.vector_store=ChromaKbStore()
        self.ingester=Ingestion()

    async def serch(self,query:str):
        """
        :param query:问题
        :return: 文档列表
        """
        #第一次检索
        first_serch=await self.vector_store.serch_first(query)
        #第二次检索
        second_serch=await self.serch_second(query)
        #合并
        sum_result=first_serch+second_serch
        #去重
        deduplicate_list=await self.deduplicate(sum_result)
        print(f"向量库：{first_serch}")
        print(f"二次召回：{second_serch}")
        print(f"去重后：{deduplicate_list}")
        #重新打分并排序
        result=await self.Rerank(query,deduplicate_list)
        return result

    async def serch_second(self,query:str):
       #基于标题关键字检索
       #1获取目录下的文件标题
        title_data=await Markdown.get_mddata(settings.CRAWL_OUTPUT_DIR)
        #2.进行标题匹配
        title_result=await self.title_match(query,title_data)
        final_result=await self.repank(title_result, query)
        base_content=[]
        #处理文档：根据标题读取文档内容
        for a in final_result:
            #打开文件
            try:
                with open(a["path"],"r",encoding="utf-8") as f:
                    content=f.read().strip()
                #判断文件内容长度
                if len(content)<1500:
                    #不切分
                    doc=Document(page_content=content,metadata={"title":a["title"],"path":a["path"]})
                    base_content.append(doc)
                else :
                    #切分(返回的是列表，用extent去掉列表格式存进去）
                    doc=await self.lang_process(content,query,a)
                    base_content.extend(doc)
            except Exception as e:
                print(e)
                return []
        return base_content

    async def deduplicate(self,docs):
        """
        去重
        :param docs:文档列表
        :return:去重后的文档列表
        """
        #空集合，用来存去重标识
        doc_set=set()
        unque=[]
        for doc in docs:
            # 正则剔除开头拼接的【上下文来源:xxx】前缀文本，得到纯净原文
           clen_content=re.sub(r"^上下文来源:.*?(?=(\n|#))","",doc.page_content,flags=re.DOTALL).strip()
            # 生成去重唯一键：(文档标题，去除来源前缀后的正文前100字符)
           key=(doc.metadata["title"],clen_content[:100])
           # 键不存在=没重复
           if key not in doc_set:
               #用来存去重标识
                doc_set.add(key)
                unque.append(doc)
        return unque

    async def Rerank(self,query,docs):
        """
        重新打分并排序，第二路已经打分了，不需要操作
        对第一路的文档和第二路的短文档操作就行
        :param query: 问题
        :param docs: 源数据
        :return:
        """
        #遍历文档
        result1 = []#第二次检索
        result2 = []#模型的第一次检索
        for index,doc in enumerate(docs):
            #判断是第一路还是第二路
            #第二路
            if "sim_score" in doc.metadata:
                result1.append((doc,doc.metadata["sim_score"]))
            else:
                result2.append(doc)
        #处理第一路文档
        if result2:
            #计算用户问题向量
            query_vec=await self.vector_store.embedding_query(query)
            #获取文档内容
            content=[doc.page_content for doc in result2]
            doc_vec=await self.vector_store.embedding_documents(content)
            sim_score=cosine_similarity([query_vec],doc_vec).flatten()
            for index,doc in enumerate(result2):
                a=Document(page_content=doc.page_content,metadata={"title":doc.metadata["title"],"sim_score":sim_score[index]})
                result1.append((a,sim_score[index]))
            #对result1的分数进行排序
            px=sorted(result1,key=lambda x:x[1],reverse=True)
            return [doc for doc,score in px[:5]]

    async def title_match(self, query, title_data):
        """
        基于jieba进行分词匹配
        给每条标题新增score相似度分值,根据分数排序留取前50个
        """
        if not query:
            return []
        weight=0.7
        #遍历title_data
        for t in title_data:
            #2.1获取标题
            title=t.get("title")
            #2.2进行分词算得分
            #2.2.1优先用字符集切
            query_char=set(query)
            title_char=set(title)
            #用jarcard 算相似度
            unique_char=query_char | title_char
            char_score=len(query_char & title_char)/len(unique_char) if len(unique_char) else 0
            #2.2.2用jieba切
            query_seg=set(jieba.cut(query))
            title_seg=set(jieba.cut(title))
            seg_score=len(query_seg & title_seg)/len(query_seg | title_seg) if len(query_seg | title_seg) else 0
            #2.2.3算分
            score=seg_score*weight+char_score*(1-weight)
            t["score"]=score
        #3.根据分数排序，获取前50个
        return sorted(title_data,key=lambda x:x["score"],reverse=True)[:50]

    async def repank(self, title_result, query):
        """
        对标题进行精排，基于向量模型，以及consine_semilarity算
        :param title_result: 源数据
        :param query: 问题
        :return:
        """
        if not title_result:
            return []
        #对问题向量化
        query_vec=await self.vector_store.embedding_query( query)
        #获取促排后的标题
        rough_title=[t["title"] for t in title_result]
        #标题的向量值
        title_vec=await self.vector_store.embedding_documents(rough_title)
        #计算相似度，越大表示越相似
        sim_score=cosine_similarity([query_vec],title_vec).flatten()
        #遍历粗排源数据
        flag=0.7
        for i,t in enumerate(title_result):
            #获取分数
            score=sim_score[i]
            if score<0:
                score=0
            #获取粗排
            rough_score=t.get("score")
            final_score=score*flag+rough_score*(1-flag)
            #精排的相似度，存放到源数据中
            t["sim_score"]=score
            t["final_score"]=final_score
        # 过滤低相似度标题
        title_result = [t for t in title_result if t["sim_score"] >= 0.5]
        return sorted(title_result,key=lambda x:x["final_score"],reverse=True)[:3]

    async def lang_process(self, content, query, a):
        """
        处理标题对应的长文本
        :param content: 文本内容
        :param query: 问题
        :param a: 对应源数据
        :return: [Document]
        """
        #对长文本切分
        chunks = self.ingester.document_spliter.split_text(content)
        #标题注入到文档块中
        chunk_title=a["title"]
        inject=[f"上下文来源：{chunk_title}\n" + chunk for chunk in chunks]
        #对问题向量化
        query_vec=await self.vector_store.embedding_query( query)
        #对文档块向量化
        chunk_vec=await self.vector_store.embedding_documents(inject)
        #计算相似度，越大表示越相似
        sim_score=cosine_similarity([query_vec],chunk_vec).flatten()
        docs=[]
        #构建最终文档对象列表
        for i,chunk in enumerate(inject):
            doc=Document(page_content=chunk,metadata={"title":chunk_title,"path":a["path"],"sim_score":sim_score[i]})
            docs.append(doc)
        #根据相似度排序，取出前三个
        return sorted(docs,key=lambda x:x.metadata["sim_score"],reverse=True)[:3]



