import jsonschema
from datetime import datetime


class RestValidators:

    @staticmethod
    def validate_candlestick_schema(response_data):
        candlestick_schema = {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "method": {"type": "string"},
                "code": {"type": "integer"},
                "result": {
                    "type": "object",
                    "properties": {
                        "instrument_name": {"type": "string"},
                        "depth": {"type": "integer"},
                        "interval": {"type": "string"},
                        "data": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "t": {"type": "integer"},
                                    "o": {"type": "string"},
                                    "h": {"type": "string"},
                                    "l": {"type": "string"},
                                    "c": {"type": "string"},
                                    "v": {"type": "string"}
                                },
                                "required": ["t", "o", "h", "l", "c", "v"]
                            }
                        }
                    },
                    "required": ["instrument_name", "interval", "data"]
                }
            },
            "required": ["id", "method", "code", "result"]
        }

        try:
            jsonschema.validate(instance=response_data, schema=candlestick_schema)
            return True, "Schema validation passed"
        except jsonschema.ValidationError as e:
            return False, f"Schema validation failed: {e}"

    @staticmethod
    def validate_candlestick_data(candlestick_data):
        validations = []

        current_timestamp = int(datetime.now().timestamp() * 1000)
        if candlestick_data['t'] > current_timestamp:
            validations.append(f"Timestamp {candlestick_data['t']} is in the future")

        price_fields = ['o', 'h', 'l', 'c']
        for field in price_fields:
            try:
                price = float(candlestick_data[field])
                if price < 0:
                    validations.append(f"Price {field} is negative: {price}")
            except ValueError:
                validations.append(f"Price {field} is not a valid number: {candlestick_data[field]}")

        try:
            high = float(candlestick_data['h'])
            low = float(candlestick_data['l'])
            open_price = float(candlestick_data['o'])
            close_price = float(candlestick_data['c'])

            if high < max(open_price, close_price):
                validations.append("High price is not the highest in the candle")
            if low > min(open_price, close_price):
                validations.append("Low price is not the lowest in the candle")

        except ValueError:
            pass

        return len(validations) == 0, validations