package com.parkease.qa.steps;

import static io.restassured.RestAssured.given;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Map;

import io.cucumber.java.en.And;
import io.cucumber.java.en.Given;
import io.cucumber.java.en.Then;
import io.cucumber.java.en.When;
import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import io.restassured.response.Response;

public class ParkingSteps {

    private String bookingId;
    private Response response;

    private void reset() {
        RestAssured.baseURI = "http://127.0.0.1:5000";
        given().when().post("/api/test/reset").then().statusCode(200);
    }

    private void createBooking() {
        Map<String, Object> payload = Map.of(
                "slot_id", "A03",
                "vehicle_type", "Car",
                "vehicle_no", "KA03AB1234",
                "duration_hours", 2);
        response = given().contentType(ContentType.JSON).body(payload)
                .when().post("/api/bookings");
        bookingId = response.jsonPath().getString("booking.booking_id");
    }

    @Given("a parking slot is available")
    public void aParkingSlotIsAvailable() {
        reset();
        assertEquals("Available", given().when().get("/api/slots/A03")
                .then().extract().path("status"));
    }

    @Given("a confirmed booking exists")
    public void aConfirmedBookingExists() {
        reset();
        createBooking();
        assertEquals(201, response.statusCode());
    }

    @When("the user books the parking slot")
    public void theUserBooksTheParkingSlot() {
        createBooking();
    }

    @When("the user cancels the booking")
    public void theUserCancelsTheBooking() {
        response = given().pathParam("id", bookingId)
                .when().delete("/api/bookings/{id}");
    }

    @Then("the booking should be confirmed")
    public void theBookingShouldBeConfirmed() {
        assertEquals(201, response.statusCode());
        assertEquals("Confirmed", response.jsonPath().getString("booking.status"));
    }

    @Then("a booking ID should be generated")
    public void aBookingIdShouldBeGenerated() {
        assertTrue(bookingId != null && bookingId.matches("PE-\\d+"));
    }

    @Then("the booking status should be Cancelled")
    public void theBookingStatusShouldBeCancelled() {
        assertEquals(200, response.statusCode());
        assertEquals("Cancelled", response.jsonPath().getString("booking.status"));
    }

    @And("the slot should be available again")
    public void theSlotShouldBeAvailableAgain() {
        String status = given().when().get("/api/slots/A03").then().extract().path("status");
        assertEquals("Available", status);
    }
}
