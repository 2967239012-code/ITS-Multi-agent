import asyncio
import json
import logging
import os

import httpx
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

@tool
async def query_knowledge(query:str):
    """
    查询电脑问题知识库服务器，用于检索与用户问题相关的技术或解决方案
    :param query: 用户问题
    """
    #1.发送请求
    async with httpx.AsyncClient() as client:
        try:
            response=await client.post(url=os.getenv("SENT_URL"),
                        json={"question":query},
                        timeout=30)
            #处理异常结果
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logging.exception("获取知识库信息失败: %s", e)
            return "获取知识库信息失败"

mcp_client = MultiServerMCPClient({
    "bailian_websearch": {
        "transport": "streamable_http",
        "url": os.getenv("DASHSCOPE_SEARCH_URL"),
        "headers": {"Authorization": f"Bearer {os.getenv('DASHSCOPE_API_KEY')}"},
        "timeout": 30
    }
})
# 提前加载 MCP 工具
mcp_tools = None
@ tool
async def get_search_result(query: str) -> str:
    """
    用来处理实时的资讯问题（查询百科知识，时事新闻，天气信息）等
    :param query: 用户问题
    :return:
    """
    global mcp_tools
    # 首次调用再加载，共用主事件循环
    try:
        if not mcp_tools:
            mcp_tools = await mcp_client.get_tools()
        res = await mcp_tools[0].ainvoke({"query": query})
        data = json.loads(res[0]["text"])
        snippets = [page["snippet"] for page in data["pages"]]
        return "\n".join(snippets)
    except Exception as e:
        logging.exception("获取资讯信息失败: %s", e)
        return "获取资讯信息失败"
