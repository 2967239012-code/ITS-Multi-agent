import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from backend.knowledge_backend.utils.setting import settings

load_dotenv()
class LLM:
    """
    LLM模型
    """
    def __init__(self):
        self.model=ChatOpenAI(
            api_key=settings.API_KEY,
            base_url=settings.BASE_URL,
            model=settings.EMBEDDING_MODEL,
            streaming=True,
            temperature=0
        )

    #工具内部调用llm
    def call(self,query):
        messages=[
            {"role":"user","content":query}
        ]
        res=self.model.invoke( messages)
        return res.content

    async def generate_answer(self, query, content):
        # 将 Document 列表格式化为带编号的参考资料文本
        refs = []
        for i, doc in enumerate(content):
            refs.append(f"{doc.page_content}\n")
        formatted_content = "\n\n".join(refs)

        propmt=f"""
        你是一位经验丰富的硬件技术专家，请基于下方的【参考资料】回答【用户问题】，回答内容一定要完整。

        【参考资料】：
        {formatted_content}

        【用户问题】：
        {query}

【回答要求】：
1. **基于事实**：严格基于【参考资料】的内容回答，严禁编造资料中未提及的信息，如果资料无法回答问题，请直接回答：”当前知识库暂时没有找到该问题的解决方案。”
2. **专有名词处理**：（重要）
    参考资料中出现的具体产品名、配件名、功能描述（如”立式全方位旋转支架”、”选件编号”等），他们的内容必须原样保留，不得泛化。
    仅当参考资料中出现明显的品牌名称（如”联想”、”ThinkPad”、”K800”）时，才可替换为通用表述（如”品牌电脑”、”设备”）。
3. **结构清晰**：
    如果是操作步骤，请使用有序列表。
    语言风格简洁、专业、直白，避免寒暄和废话，但是内容要齐全。
4. 引用来源：在回答的最后，请列出你参考的【资料#】的编号，编号需与【参考资料】中的知识库的编号对应。若编号重复，只需回复一次
    重复的编号
        """
        response= self.call(propmt)
        return response


model1=ChatOpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    model="qwen3.6-plus",
    temperature=0
)

mode2=ChatOpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
    model="deepseek-v4-flash",
    temperature=0
)


