import time

from lib.rest.api_client import RestAPIClient
from lib.websocket.websocket_client import WebSocketClient
from lib.websocket.message_handlers import MessageHandlers
from utils.logger import setup_logger
import logging


def before_all(context):
    """在所有场景之前执行"""
    # 设置日志
    setup_logger('crypto_automation')
    context.logger = logging.getLogger('crypto_automation')

    # 初始化客户端
    context.rest_client = RestAPIClient()
    context.ws_client = WebSocketClient()
    context.message_handlers = MessageHandlers()

    # 注册消息处理器
    context.ws_client.register_message_handler(
        "subscribe",
        context.message_handlers.handle_subscription_response
    )

    context.logger.info("测试框架初始化完成")


def before_scenario(context, scenario):
    """在每个场景之前执行"""
    context.logger.info(f"开始执行场景: {scenario.name}")

    # 清除之前的状态
    if hasattr(context, 'message_handlers'):
        context.message_handlers.clear_messages()

    context.scenario_start_time = time.time()


def after_scenario(context, scenario):
    """在每个场景之后执行"""
    scenario_duration = time.time() - context.scenario_start_time
    context.logger.info(f"场景执行完成: {scenario.name} - 耗时: {scenario_duration:.2f}秒")

    # 清理WebSocket连接
    if hasattr(context, 'ws_client') and context.ws_client.connected:
        context.ws_client.close()


def after_all(context):
    """在所有场景之后执行"""
    context.logger.info("所有测试执行完成")

    # 确保所有连接关闭
    if hasattr(context, 'ws_client') and context.ws_client.connected:
        context.ws_client.close()