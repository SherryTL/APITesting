import time
import random

def generate_unique_id():
    """生成唯一ID"""
    return int(time.time() * 1000) + random.randint(1, 1000)

def timestamp_to_datetime(timestamp):
    """时间戳转换为可读日期时间"""
    from datetime import datetime
    return datetime.fromtimestamp(timestamp / 1000).strftime('%Y-%m-%d %H:%M:%S')