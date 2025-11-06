Feature: Crypto.com Public Get Candlestick API
  As a trader
  I want to  retrieve candlestick data
  So that I can analyze market trends

  Background:
    Given I have the Crypto.com API client

  @first
  Scenario: Retrieve candlestick data with valid parameters
    When I request candlestick data for instrument "BTC_USDT" with timeframe "1m"
    Then the  response status code should be 200
    And the response should contain valid candlestick data
    And the response time should be less than 2 seconds

  Scenario: Retrieve candlestick data with count parameters
    When I request candlestick data for instrument "ETH_USDT" with timeframe "5m" and count 10
    Then the  response status code should be 200
    And the response should contain exactly 10 candlesticks
    And each candlestick should have valid structure

  Scenario: Retrieve candlestick data with custom time range
    When I request candlestick data for instrument "BTC_USDT" with timeframe "1h" from timestamp 1609459200000 to 1609545600000
    Then the  response status code should be 200
    And all the candlesticks should be within the specified time range

  Scenario: Handle request with invalid parameters
    When I request candlestick data for instrument "INVALID_PAIR" with timeframe "1m"
    Then the  response status code should be 400 or 404
    And the response time should indicate an error

  Scenario: Handle request with invalid timeframe
    When I request candlestick data for instrument "BTC_USDT" with timeframe "invalid_timeframe"
    Then the  response status code should be 400
    And the response time should indicate an invalid timeframe

  Scenario Outline: Verify different timeframes are supported
    When I request candlestick data for instrument "BTC_USDT" with timeframe "<timeframe>"
    Then the  response status code should be 200
    And the interval in response should match "<timeframe>"
    Examples:
      | timeframe |
      | 1m        |
      | 5m        |
      | 15m       |
      | 1h        |
      | 4h        |
      | 1d        |


