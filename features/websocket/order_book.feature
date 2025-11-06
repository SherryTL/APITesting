Feature: Crypto.com WebSocket API - Order Book Data
  As a trader
  I want to subscribe to order book data via WebSocket
  So that I can get real-time market depth information

  Background:
    Given I have the WebSocket client setup

    @firstWb
  Scenario: Successfully subscribe to order book channel
    When I subscribe to order book for instrument "BTC_USDT" with depth 10
    Then I should receive a successful subscription response
    And I should receive an order book snapshot within 5 seconds
    And the snapshot should contain valid order book data for "BTC_USDT"

  Scenario: Receive order book updates after subscription
    When I subscribe to order book for instrument "ETH_USDT" with depth 20
    Then I should receive a successful subscription response
    And I should receive at least 3 order book updates within 10 seconds

  Scenario: Unsubscribe from order book channel
    When I subscribe to order book for instrument "BTC_USDT" with depth 10
    And I unsubscribe from order book for instrument "BTC_USDT" with depth 10
    Then I should receive a successful unsubscription response

  Scenario: Handle subscription with invalid instrument
    When I subscribe to order book for instrument "INVALID_PAIR" with depth 10
    Then I should receive an error response

  Scenario Outline: Test different valid depths
    When I subscribe to order book for instrument "BTC_USDT" with depth <depth>
    Then I should receive a successful subscription response
    And the order book should contain exactly <depth> levels on each side
    Examples:
      | depth |
      | 5     |
      | 10    |
      | 20    |
      | 50    |