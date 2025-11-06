import websocket
import json
import threading
import time
import logging
from queue import Queue
from lib.config import Config


class WebSocketClient:
    def __init__(self):
        self.ws_thread = None
        self.ws = None
        self.connected = False
        self.messages = Queue()
        self.subscriptions = set()
        self.message_handlers = {}
        self.logger = logging.getLogger(__name__)
        self.connection_attempts = 0

    def connect(self, max_attempts=None):
        """建立WebSocket连接"""
        if max_attempts is None:
            max_attempts = Config.WS_RECONNECT_ATTEMPTS

        while self.connection_attempts < max_attempts and not self.connected:
            try:
                self.connection_attempts += 1
                self.logger.info(f"连接尝试 {self.connection_attempts}/{max_attempts}")

                self.ws = websocket.WebSocketApp(
                    Config.WS_BASE_URL,
                    on_open=self._on_open,
                    on_message=self._on_message,
                    on_error=self._on_error,
                    on_close=self._on_close
                )

                # 在单独线程中启动WebSocket
                self.ws_thread = threading.Thread(target=self.ws.run_forever)
                self.ws_thread.daemon = True
                self.ws_thread.start()

                # 等待连接
                start_time = time.time()
                while not self.connected and time.time() - start_time < Config.WS_CONNECTION_TIMEOUT:
                    time.sleep(0.1)

                if self.connected:
                    self.logger.info("WebSocket连接成功")
                    return True
                else:
                    self.logger.warning(f"连接尝试 {self.connection_attempts} 超时")

            except Exception as e:
                self.logger.error(f"连接尝试 {self.connection_attempts} 失败: {e}")

            if not self.connected and self.connection_attempts < max_attempts:
                time.sleep(1)  # 重试前等待

        return self.connected

    def _on_open(self, ws):
        self.connected = True
        self.connection_attempts = 0
        self.logger.info("WebSocket连接已打开")

    def _on_message(self, ws, message):
        try:
            data = json.loads(message)
            self.messages.put(data)
            self.logger.debug(f"收到消息: {data}")

            # 调用注册的消息处理器
            method = data.get('method')
            if method in self.message_handlers:
                self.message_handlers[method](data)

        except json.JSONDecodeError as e:
            self.logger.error(f"解析消息失败: {e}")

    def _on_error(self, ws, error):
        self.logger.error(f"WebSocket错误: {error}")

    def _on_close(self, ws, close_status_code, close_msg):
        self.connected = False
        self.logger.info(f"WebSocket连接已关闭: {close_status_code} - {close_msg}")

    def subscribe_order_book(self, instrument_name, depth):
        """订阅订单簿频道"""
        channel = Config.get_ws_channel(instrument_name, depth)

        subscription_msg = {
            "id": int(time.time() * 1000),
            "method": "subscribe",
            "params": {
                "channels": [channel]
            }
        }

        self._send_message(subscription_msg)
        self.subscriptions.add(channel)
        return subscription_msg["id"]

    def unsubscribe_order_book(self, instrument_name, depth):
        """取消订阅订单簿频道"""
        channel = Config.get_ws_channel(instrument_name, depth)

        unsubscribe_msg = {
            "id": int(time.time() * 1000),
            "method": "unsubscribe",
            "params": {
                "channels": [channel]
            }
        }

        self._send_message(unsubscribe_msg)
        self.subscriptions.discard(channel)
        return unsubscribe_msg["id"]

    def _send_message(self, message):
        if self.connected and self.ws:
            try:
                self.ws.send(json.dumps(message))
                self.logger.debug(f"发送消息: {message}")
            except Exception as e:
                self.logger.error(f"发送消息失败: {e}")
                raise

    def wait_for_message(self, timeout=None):
        if timeout is None:
            timeout = Config.WS_MESSAGE_TIMEOUT

        try:
            return self.messages.get(timeout=timeout)
        except:
            raise TimeoutError(f"{timeout}秒内未收到消息")

    def get_messages(self, count=1, timeout=None):
        messages = []
        for _ in range(count):
            try:
                message = self.wait_for_message(timeout)
                messages.append(message)
            except TimeoutError:
                break
        return messages

    def register_message_handler(self, method, handler):
        self.message_handlers[method] = handler

    def close(self):
        if self.ws:
            self.ws.close()
        self.connected = False