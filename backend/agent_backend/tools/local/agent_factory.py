import asyncio

from langchain_core.tools import tool
from loguru import logger

from backend.agent_backend.multi_agent.service_agent import service_agent
from backend.agent_backend.multi_agent.teachical_angent import teachnical_agent
@ tool
async def teachical_expert(query):
    """
    【技术专家】处理技术咨询，设备故障，维修建议以及实时资讯（如：股价，新闻，天气）
    当用户询问：
    1.“怎么样”，“为什么坏了”，“如何操作”等技术问题
    2.“今天股价”，“现在天气”等实时信息
    请调用这个工具
    :param query:用户问题
    :return:
    """
    try:
        logger.info("调用技术专家")
        response=await teachnical_agent.ainvoke({"messages": [{"role": "user", "content": query}]})
        return response["messages"][-1].content
    except Exception as e:
        return "抱歉，技术专家无法回答该问题。"

@ tool
async def service_export(query):
    """
    【服务站专家】处理线下服务站查询，位置查找和地图导航要求
    当用户询问：
    1.“抚慰金的维修点”，“找小米之家”（服务站查询）
    2.“怎么去xxx”，“导航到xxx”（路径查询）
    3.任何涉及地理位置和线下门店的请求
    请调用此工具
    :param query:用户问题
    :return:
    """
    try:
        logger.info("调用服务站专家")
        response=await service_agent.ainvoke({"messages": [{"role": "user", "content": query}]})
        return response["messages"][-1].content
    except Exception as e:
        return "抱歉，服务站专家无法回答该问题。"
