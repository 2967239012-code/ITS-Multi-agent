import os

import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3 import Retry

from backend.agent_backend.tools.common_tools.get_ip import get_ip_stun

load_dotenv()
#创建重试机制
def retry_request():
    #创建session对象
    session = requests.Session()
    #定义重试机制
    retry_strategy=Retry(
        total=3,
        status_forcelist=[429, 500, 502, 503, 504],
        #规避因子
        backoff_factor=1
    )
    http=HTTPAdapter(max_retries=retry_strategy)
    session.mount('http://', http)
    session.mount('https://', http)
    return session

#发请求
def safe_request(url:str,params:dict):
    session=retry_request()
    response=session.get(url,params=params,timeout=10)
    response.raise_for_status()
    return response.json()

async def IP_get_location(ip):
    """
    根据ip获取经纬度
    :param ip:
    :return:
    """
    url = f"https://api.map.baidu.com/location/ip"
    params = {
        "ak": os.getenv("BD_KEY"),
        "ip": ip,
        "coor": "bd09ll"
    }
    result=safe_request(url, params)
    return result["content"]["point"]


