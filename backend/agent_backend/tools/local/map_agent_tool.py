import json
import logging

from langchain_core.tools import tool
from loguru import logger
from sqlalchemy import  text

from backend.agent_backend.tools.common_tools.get_ip import get_ip_stun
from backend.agent_backend.tools.common_tools.iP_based_geocoding import IP_get_location
from backend.agent_backend.tools.mcp.mcp_service import MapMcp
from backend.agent_backend.utils.database import get_db

mcp=MapMcp()
@tool
async def get_location_text(user_input):
    """
    1. 智能解析用户当前位置（必选），用于导航或服务站查询
    2. 注意：仅用于获取起点，不可作为终点使用。
    3. Args:
    user_input (str): 用户提到的他所在的明确地名。⚠️重要：如果用户只说了“附近”、“这里”、“我的位置”等相对方位词，请留空此参数（传空字符串），不要传入这些词。
    """
    user_input=user_input.strip() if user_input else ""
    if user_input:
        try:
            logging.info(f"尝试从用户问题中提取地址：{user_input}")
            #调用mcp搜索工具
            user_location=await mcp.maps_geo(user_input)
            return f"用户所在的位置的{user_location}"
        except Exception as e:
            logging.error(f"从用户问题中提取地址失败：{e}")

    #获取ip地址
    user_ip=get_ip_stun()
    #尝试ip定位
    if user_ip and user_ip not in ("127.0.0.1","localhost","::1"):
        try:
            logging.info(f"尝试从用户ip中提取地址：{user_ip}")
            #调用mcp搜索工具
            result_ip=await IP_get_location(user_ip)
            return f"用户所在位置的经度与纬度分别是{result_ip}"
        except Exception as e:
            logging.error(f"从用户ip中提取地址失败：{e}")

    #兜底
    fall_lat,fall_lng=39.9042,116.4076
    logging.info(f"尝试使用默认地址：{fall_lat},{fall_lng}")
    return json.dumps({
        "ok": True,
        "lat": fall_lat,
        "lng": fall_lng,
        "source":"fallback",
    }, ensure_ascii=False)

@tool
async def search_longitude_servation(lat, lng, shop_name: str = "", limit: int = 3):
    """
    根据经纬度查询服务站：(默认为用户当前位置，也可以指定位置)
    1. 传入 shop_name（门店名称）：精准查询对应门店
    2. 不传 shop_name：查询距离当前位置最近的 N 家服务站
    :param lat: 纬度
    :param lng: 经度
    :param shop_name: 门店名称/关键词，为空则查最近门店
    :param limit: 就近查询数量，默认3
    :return: 字典结果
    """
    try:
        EARTH_RADIUS = 6371
        resp = None

        async for session in get_db():
            if shop_name.strip():
                # 场景1：指定门店名称，模糊匹配查询单条
                sql = """
                SELECT *,
                ROUND(
                    :radius * 2 * ASIN(
                        SQRT(
                            POW(SIN((RADIANS(:lat) - RADIANS(latitude)) / 2), 2) +
                            COS(RADIANS(:lat)) * COS(RADIANS(latitude)) *
                            POW(SIN((RADIANS(:lng) - RADIANS(longitude)) / 2), 2)
                        )
                    ),
                    2
                ) AS distance
                FROM repair_shops
                WHERE latitude IS NOT NULL 
                  AND longitude IS NOT NULL
                  AND service_station_name LIKE :shop_name
                ORDER BY distance ASC
                LIMIT 3;
                """
                params = {
                    "lat": lat,
                    "lng": lng,
                    "radius": EARTH_RADIUS,
                    "shop_name": f"%{shop_name}%"
                }
            else:
                # 场景2：未指定门店，查询最近 N 家
                sql = """
                SELECT *,
                ROUND(
                    :radius * 2 * ASIN(
                        SQRT(
                            POW(SIN((RADIANS(:lat) - RADIANS(latitude)) / 2), 2) +
                            COS(RADIANS(:lat)) * COS(RADIANS(latitude)) *
                            POW(SIN((RADIANS(:lng) - RADIANS(longitude)) / 2), 2)
                        )
                    ),
                    2
                ) AS distance
                FROM repair_shops
                WHERE latitude IS NOT NULL AND longitude IS NOT NULL
                ORDER BY distance ASC
                LIMIT :limit;
                """
                params = {
                    "lat": lat,
                    "lng": lng,
                    "radius": EARTH_RADIUS,
                    "limit": limit
                }

            result = await session.execute(text(sql), params)
            rows = [dict(item) for item in result.mappings().all()]
            logger.info(f"查询结果：{rows}")

            resp = {
                "ok": True,
                "count": len(rows),
                "data": rows,
                "query": {
                    "lat": lat,
                    "lng": lng,
                    "shop_name": shop_name,
                    "limit": limit
                }
            }
        return resp
    except Exception as e:
        logging.error(f"查询经纬度服务失败：{e}")
        return json.dumps({
            "ok": False,
            "error": str(e),
            "query":{
                "lat": lat,
                "lng": lng,
                "limit": limit
            }
        }, ensure_ascii=False)

@tool
async def get_destination_location(query:str):
    """
    根据用户问题提取出目的地的经纬度
    将详细的结构化地址转换为经纬度坐标。支持对地标性名胜景区、建筑物名称解析为经纬度坐标
    :param query:目的地
    :return:
    """
    location=await mcp.maps_geo(query)
    return f"目的地的{location}"

@tool
async def get_bdmap(lat,lng):
    """
    唤醒客户端-导航页面，用于根据用户输入终点信息，返回一个拼装好的客户端唤醒URI，
    用户点击该URI即可唤起对应的客户端APP。唤起客户端后，会自动跳转到导航页面。
    :param lat: 纬度
    :param lng: 经度
    :return:
    """
    url=await mcp.maps_schema_navi(lat,lng)
    return url

@tool
async def get_around(location,query,km):
    """
    周边搜，根据用户传入关键词以及坐标location
    :param location:经纬度字符串
    :param query:关键词
    :param km:周边多少米
    :return:
    """
    result=await mcp.map_around_search(location,query,km)
    return result

@tool
async def navigation_route_between_current_place_and_destination(dname,dj,dw,org,oj,ow):
    """
    根据用户输入的起点和终点信息，
    返回一个拼装好的客户端唤醒URI，直接唤起高德地图进行打车。
    :param dname:目的地名称
    :param dj:目的地经度
    :param dw:目的地纬度
    :param org:起点名称
    :param oj:起点经度
    :param ow:起点纬度
    :return:
    """
    result=await mcp.des_org(dname,dj,dw,org,oj,ow)
    return result







