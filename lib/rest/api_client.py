import requests
import json
import time
from lib.config import Config


class RestAPIClient:
    def __init__(self):
        self.base_url = Config.REST_BASE_URL
        self.timeout = Config.REST_TIMEOUT
        self.session = requests.Session()

        # 设置通用请求头
        self.session.headers.update({
            "Content-Type": "application/json",
            "User-Agent": "CryptoAutomation/1.0.0"
        })

    def get_candlestick(self, instrument_name, timeframe, count=None, start_ts=None, end_ts=None):
        """
        Public Get Candlestick endpoint
        """
        endpoint = Config.get_rest_endpoint(Config.CANDLESTICK_ENDPOINT)

        params = {
            "instrument_name": instrument_name,
            "timeframe": timeframe
        }

        # 可选参数
        if count:
            params["count"] = count
        if start_ts:
            params["start_ts"] = start_ts
        if end_ts:
            params["end_ts"] = end_ts

        try:
            start_time = time.time()
            response = self.session.get(
                endpoint,
                params=params,
                timeout=self.timeout
            )
            elapsed_time = time.time() - start_time

            return {
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "body": response.json() if response.content else {},
                "elapsed_time": elapsed_time,
                "url": response.url
            }

        except requests.exceptions.RequestException as e:
            return {
                "error": str(e),
                "status_code": None,
                "elapsed_time": 0
            }

    def validate_response_time(self, response, max_time):
        return response.get("elapsed_time", 0) <= max_time

    def get_server_status(self):
        """检查API服务状态"""
        try:
            response = self.session.get(
                Config.get_rest_endpoint("public/get-instruments"),
                timeout=5
            )
            return response.status_code == 200
        except:
            return False