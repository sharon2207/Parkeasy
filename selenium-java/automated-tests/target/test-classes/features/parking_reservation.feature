Feature: Parking reservation

  Scenario: Book an available parking slot
    Given a parking slot is available
    When the user books the parking slot
    Then the booking should be confirmed
    And a booking ID should be generated

  Scenario: Cancel a confirmed booking
    Given a confirmed booking exists
    When the user cancels the booking
    Then the booking status should be Cancelled
    And the slot should be available again
