import jsonschema
from datetime import datetime


class WebSocketValidators:

    @staticmethod
    def validate_subscription_response(message):
        subscription_schema = {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "code": {"type": "integer"},
                "method": {"type": "string"},
                "result": {"type": "object"}
            },
            "required": ["id", "code", "method"]
        }

        try:
            jsonschema.validate(instance=message, schema=subscription_schema)
            return True, "Subscription response validation passed"
        except jsonschema.ValidationError as e:
            return False, f"Subscription response validation failed: {e}"

    @staticmethod
    def validate_order_book_snapshot(message):
        snapshot_schema = {
            "type": "object",
            "properties": {
                "method": {"type": "string"},
                "result": {
                    "type": "object",
                    "properties": {
                        "instrument_name": {"type": "string"},
                        "subscription": {"type": "string"},
                        "channel": {"type": "string"},
                        "depth": {"type": "integer"},
                        "data": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "bids": {
                                        "type": "array",
                                        "items": {
                                            "type": "array",
                                            "items": [
                                                {"type": "string"},
                                                {"type": "string"},
                                                {"type": "integer"}
                                            ],
                                            "minItems": 3,
                                            "maxItems": 3
                                        }
                                    },
                                    "asks": {
                                        "type": "array",
                                        "items": {
                                            "type": "array",
                                            "items": [
                                                {"type": "string"},
                                                {"type": "string"},
                                                {"type": "integer"}
                                            ],
                                            "minItems": 3,
                                            "maxItems": 3
                                        }
                                    },
                                    "t": {"type": "integer"}
                                },
                                "required": ["bids", "asks", "t"]
                            }
                        }
                    },
                    "required": ["instrument_name", "subscription", "channel", "data"]
                }
            },
            "required": ["method", "result"]
        }

        try:
            jsonschema.validate(instance=message, schema=snapshot_schema)
            return True, "Order book snapshot validation passed"
        except jsonschema.ValidationError as e:
            return False, f"Order book snapshot validation failed: {e}"

    @staticmethod
    def validate_order_book_data(order_book_data):
        validations = []

        for side in ['bids', 'asks']:
            orders = order_book_data.get(side, [])
            for i, order in enumerate(orders):
                if len(order) != 3:
                    validations.append(f"{side} order {i} has invalid structure")
                    continue

                try:
                    price = float(order[0])
                    quantity = float(order[1])
                    num_orders = int(order[2])

                    if price <= 0:
                        validations.append(f"{side} order {i} has invalid price: {price}")
                    if quantity <= 0:
                        validations.append(f"{side} order {i} has invalid quantity: {quantity}")
                    if num_orders < 0:
                        validations.append(f"{side} order {i} has invalid order count: {num_orders}")

                except ValueError:
                    validations.append(f"{side} order {i} has non-numeric values")

        timestamp = order_book_data.get('t', 0)
        current_time = int(datetime.now().timestamp() * 1000)
        if timestamp > current_time:
            validations.append(f"Timestamp {timestamp} is in the future")

        return len(validations) == 0, validations

    @staticmethod
    def validate_bids_asks_order(bids, asks):
        validations = []

        bid_prices = [float(bid[0]) for bid in bids]
        if bid_prices != sorted(bid_prices, reverse=True):
            validations.append("Bids are not in descending price order")

        ask_prices = [float(ask[0]) for ask in asks]
        if ask_prices != sorted(ask_prices):
            validations.append("Asks are not in ascending price order")

        if bid_prices and ask_prices:
            highest_bid = max(bid_prices)
            lowest_ask = min(ask_prices)
            if highest_bid >= lowest_ask:
                validations.append(f"Bid-ask overlap detected: highest bid {highest_bid} >= lowest ask {lowest_ask}")

        return len(validations) == 0, validations