from behave import given, when, then
import time
from lib.config import Config
from lib.websocket.validators import WebSocketValidators


@given('I have the WebSocket client setup')
def step_impl(context):
    assert context.ws_client.connect(), "Failed to connect WebSocket"


@when('I subscribe to order book for instrument "{instrument}" with depth {depth}')
def step_impl(context, instrument, depth):
    context.subscription_id = context.ws_client.subscribe_order_book(
        instrument, int(depth)
    )
    context.current_instrument = instrument
    context.current_depth = int(depth)


@when('I unsubscribe from order book for instrument "{instrument}" with depth {depth}')
def step_impl(context, instrument, depth):
    context.unsubscription_id = context.ws_client.unsubscribe_order_book(
        instrument, int(depth)
    )


@then('I should receive a successful subscription response')
def step_impl(context):
    message = context.ws_client.wait_for_message(timeout=5)

    is_valid, validation_msg = WebSocketValidators.validate_subscription_response(message)
    assert is_valid, f"Subscription response validation failed: {validation_msg}"
    assert message.get('code') == 0, f"Subscription failed with code: {message.get('code')}"

    context.subscription_response = message


@then('I should receive an order book snapshot within {seconds} seconds')
def step_impl(context, seconds):
    message = context.ws_client.wait_for_message(timeout=int(seconds))

    is_valid, validation_msg = WebSocketValidators.validate_order_book_snapshot(message)
    assert is_valid, f"Snapshot validation failed: {validation_msg}"

    context.snapshot_message = message


@then('the snapshot should contain valid order book data for "{instrument}"')
def step_impl(context, instrument):
    snapshot_data = context.snapshot_message['result']['data'][0]

    is_valid, errors = WebSocketValidators.validate_order_book_data(snapshot_data)
    assert is_valid, f"Order book data validation errors: {errors}"

    actual_instrument = context.snapshot_message['result']['instrument_name']
    assert actual_instrument == instrument, f"Expected {instrument}, got {actual_instrument}"


@then('I should receive at least {count} order book updates within {seconds} seconds')
def step_impl(context, count, seconds):
    updates_received = 0
    start_time = time.time()

    while time.time() - start_time < int(seconds) and updates_received < int(count):
        try:
            message = context.ws_client.wait_for_message(timeout=1)
            if message.get('method') == 'update':
                updates_received += 1
                is_valid, validation_msg = WebSocketValidators.validate_order_book_snapshot(message)
                assert is_valid, f"Update validation failed: {validation_msg}"
        except TimeoutError:
            continue

    assert updates_received >= int(count), f"Expected at least {count} updates, got {updates_received}"


@then('I should receive a successful unsubscription response')
def step_impl(context):
    message = context.ws_client.wait_for_message(timeout=5)

    is_valid, validation_msg = WebSocketValidators.validate_subscription_response(message)
    assert is_valid, f"Unsubscription response validation failed: {validation_msg}"
    assert message.get('code') == 0, f"Unsubscription failed with code: {message.get('code')}"


@then('I should receive an error response')
def step_impl(context):
    message = context.ws_client.wait_for_message(timeout=5)

    is_valid, validation_msg = WebSocketValidators.validate_subscription_response(message)
    assert is_valid, f"Response validation failed: {validation_msg}"
    assert message.get('code') != 0, f"Expected error but got success code: {message.get('code')}"


@then('the order book should contain exactly {depth} levels on each side')
def step_impl(context, depth):
    snapshot_data = context.snapshot_message['result']['data'][0]
    bids_count = len(snapshot_data['bids'])
    asks_count = len(snapshot_data['asks'])

    assert bids_count == int(depth), f"Expected {depth} bids, got {bids_count}"
    assert asks_count == int(depth), f"Expected {depth} asks, got {asks_count}"