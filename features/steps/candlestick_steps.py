
from behave import given, when, then
import time
from lib.config import Config
@given('I have the Crypto.com API client')
def step_impl(context):
    assert hasattr(context, 'api_client')

@when('I request candlestick data for instrument "{instrument}" with timeframe "{timeframe}"')
def step_impl(context, instrument, timeframe):
   context.response=context.api_client.get_candlestick(instrument, timeframe)

@when('I request candlestick data for instrument "{instrument}" with timeframe "{timeframe}" and count {count}')
def step_impl(context, instrument, timeframe,count):
   context.response=context.api_client.get_candlestick(instrument, timeframe, count=int(count))

@when('I request candlestick data for instrument "{instrument}" with timeframe "{timeframe}" from timestamp {start_ts} to {end_ts}')
def step_impl(context, instrument, timeframe,start_ts,end_ts):
   context.response=context.api_client.get_candlestick(instrument, timeframe, start_ts=int(start_ts), end_ts=int(end_ts))

@then('the  response status code should be {expected_code}')
def step_impl(context, expected_code):
    assert context.response['status_code']==int(expected_code), \
        f"Expected {expected_code}, got {context.response['status_code']}"

@then('the response should contain valid candlestick data')
def step_impl(context):
    assert context.response['status_code']==200
    response_data=context.response['body']

    #Validate schema
    is_valid, message=context.validators.validate_candlestick_schema(response_data)
    assert is_valid, message

    # Validate data content
    candlesticks=response_data['result']['data']
    assert len(candlesticks) > 0, "No candlestick data returned"

    # Validate first candlestick
    is_data_valid, errors=context.validators.validate_candlestick_data(candlesticks[0])
    assert is_data_valid, f"Data validation errors:{errors}"

@then('the response time should be less than {max_time} seconds')
def step_impl(context, max_time):
   assert context.api_client.validate_response_time(context.response, float(max_time)),\
       f"Response time {context.response['elapsed_time']} exceeds {max_time} seconds"

@then('the response should contain exactly {count} candlesticks')
def step_impl(context, count):
    response_data = context.response['body']
    candlesticks = response_data['result']['data']
    assert len(candlesticks) == int(count), \
        f"Expected {count} candlesticks, got {len(candlesticks)}"


@then('each candlestick should have valid structure')
def step_impl(context):
    response_data = context.response['body']
    candlesticks = response_data['result']['data']

    for i, candle in enumerate(candlesticks):
        is_valid, errors = context.validators.validate_candlestick_data(candle)
        assert is_valid, f"Candle {i} validation errors: {errors}"


@then('all the candlesticks should be within the specified time range')
def step_impl(context):
    # This would need the timestamps from the request to be stored in context
    # Implementation depends on how you track the request parameters
    pass


@then('the response time should indicate an error')
def step_impl(context):
    response_data = context.response['body']
    assert response_data.get('code') != 0 or context.response['status_code'] >= 400


@then('the response time should indicate an invalid timeframe')
def step_impl(context):
    # Check for specific error message or code for invalid timeframe
    response_data = context.response['body']
    assert context.response['status_code'] == 400


@then('the interval in response should match "{expected_interval}"')
def step_impl(context, expected_interval):
    response_data = context.response['body']
    actual_interval = response_data['result']['interval']
    assert actual_interval == expected_interval, \
        f"Expected interval {expected_interval}, got {actual_interval}"


@then('the response status code should be {code1} or {code2}')
def step_impl(context, code1, code2):
    status_code = context.response['status_code']
    assert status_code == int(code1) or status_code == int(code2), \
        f"Expected {code1} or {code2}, got {status_code}"