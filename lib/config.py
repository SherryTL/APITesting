class Config:
    # REST API 配置
    REST_BASE_URL = "https://uat-api.3ona.co/exchange/v1"
    REST_TIMEOUT = 30

    # WebSocket 配置
    WS_BASE_URL = "wss://uat-api.3ona.co/exchange/v1/market"
    WS_CONNECTION_TIMEOUT = 10
    WS_RECONNECT_ATTEMPTS = 3
    WS_MESSAGE_TIMEOUT = 30

    # 通用测试参数
    VALID_INSTRUMENTS = ["BTC_USDT", "ETH_USDT", "ADA_USDT", "SOL_USDT"]
    VALID_DEPTHS = [5, 10, 20, 50]
    VALID_TIMEFRAMES = ["1m", "5m", "15m", "30m", "1h", "4h", "1d", "1w", "1M"]

    # 端点配置
    CANDLESTICK_ENDPOINT = "public/get-candlestick"
    ORDER_BOOK_CHANNEL = "book.{instrument_name}.{depth}"

    @classmethod
    def get_rest_endpoint(cls, endpoint):
        return f"{cls.REST_BASE_URL}/{endpoint}"

    @classmethod
    def get_ws_channel(cls, instrument_name, depth):
        return f"book.{instrument_name}.{depth}"