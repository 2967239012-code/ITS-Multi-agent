import requests
class KnowledgeClient:
    #提供方法，获取网站知识库
    @staticmethod
    def get_knowledge_base(knowledge_no:int):
        #根据知识库编号，获取知识库内
        #定义url
        knowledge_base_url="https://iknow.lenovo.com.cn/knowledgeapi/api/knowledge/knowledgeDetails"
        #定义参数
        params={"knowledgeNo":knowledge_no}
        #发送请求
        response=requests.get(knowledge_base_url,params=params,timeout=10)
        #得到结果
        response_dict=response.json()
        #获取data
        return response_dict.get("data")







