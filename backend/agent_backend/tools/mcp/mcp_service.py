import json
import os

import httpx
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import  streamable_http_client

from backend.agent_backend.tools.common_tools.get_ip import get_ip_stun

load_dotenv()

class MapMcp:
    """
    高德地图MCP接口
    """
    def __init__(self):
        self.api_key = os.getenv("DASHSCOPE_API_KEY")
        self.url="https://dashscope.aliyuncs.com/api/v1/mcps/amap-maps/mcp"
        self.headers={"Authorization": f"Bearer {self.api_key}"}

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass

    # 发请求
    async def _call_mcp_tool(self, tool_name: str, params: dict):
        http_client = httpx.AsyncClient(headers=self.headers)
        async with streamable_http_client(self.url, http_client=http_client) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                return await session.call_tool(tool_name, arguments=params)

    async def maps_schema_navi(self, lat, lng):
        """
        Schema唤醒客户端-导航页面，用于根据用户输入终点信息，返回一个拼装好的客户端唤醒URI，
        用户点击该URI即可唤起对应的客户端APP。唤起客户端后，会自动跳转到导航页面。
        :param lat:终点纬度
        :param lng:终点经度
        :return:
        """
        resp=await self._call_mcp_tool("maps_schema_navi", {"lat": lat, "lon": lng})
        return resp.content[0].text

    async def maps_geo(self,address):
        """
        将详细的结构化地址转换为经纬度坐标。支持对地标性名胜景区、建筑物名称解析为经纬度坐标
        :param address:
        :return:经度，纬度
        """
        result=await self._call_mcp_tool("maps_geo", {"address": address})
        text = result.content[0].text
        data = json.loads(text)
        location = data["results"][0]["location"]
        return  f"经度与纬度分别是：{location}"

    async def map_around_search(self, location, query,km:int=3000):
        """
        AroundSearch 周边搜索，根据用户输入的经纬度，返回周边的POI信息
        :param lat:
        :param lng:
        :param query:
        :return:
        """
        result=await self._call_mcp_tool("maps_around_search", {"location": location, "keywords": query, "radius": km})
        res=result.content[0].text
        return json.loads(res)

    async def des_org(self,dname,dj,dw,org,oj,ow):
        """根据用户输入的起点和终点信息，
        返回一个拼装好的客户端唤醒URI，直接唤起高德地图进行打车。直接展示生成的链接，不需要总结"""
        result=await self._call_mcp_tool("maps_schema_take_taxi",
                                         {
                                             "dname":dname,
                                             "dlon":dj,
                                             "dlat":dw,
                                             "sname":org,
                                             "slon":oj,
                                             "slat":ow
                                         })
        return result.content[0].text
