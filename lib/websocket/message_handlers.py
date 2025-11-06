import logging
from lib.websocket.validators import WebSocketValidators


class MessageHandlers:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.validators = WebSocketValidators()
        self.subscription_responses = []
        self.snapshot_messages = []
        self.update_messages = []

    def handle_subscription_response(self, message):
        self.subscription_responses.append(message)
        self.logger.info(f"Subscription response: {message}")

    def handle_snapshot(self, message):
        self.snapshot_messages.append(message)
        self.logger.info("Order book snapshot received")

    def handle_update(self, message):
        self.update_messages.append(message)
        self.logger.info("Order book update received")

    def clear_messages(self):
        self.subscription_responses.clear()
        self.snapshot_messages.clear()
        self.update_messages.clear()