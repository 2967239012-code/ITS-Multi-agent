import logging

import stun


def get_ip_stun():
    """获取本机公网ip"""
    try:
        #默认使用公网的stun服务器
        nat_type, ip, port = stun.get_ip_info()
        return  ip
    except Exception as e:
        logging.error(f"获取本机公网ip失败: {e}")
        return "获取本机公网ip失败"
