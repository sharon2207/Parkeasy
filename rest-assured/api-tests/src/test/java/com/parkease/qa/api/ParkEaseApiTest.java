package com.parkease.qa.api;

import static io.restassured.RestAssured.given;
import static org.hamcrest.Matchers.is;
import static org.hamcrest.Matchers.matchesPattern;

import java.util.Map;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;

public class ParkEaseApiTest {

    @BeforeEach
    void setUp() {
        RestAssured.baseURI = "http://127.0.0.1:5000";
        given().when().post("/api/test/reset").then().statusCode(200);
    }

    @Test
    void returnsAllSlotsAndStatistics() {
        given().when().get("/api/slots").then().statusCode(200)
                .body("slots.size()", is(8));
        given().when().get("/api/stats").then().statusCode(200)
                .body("total_slots", is(8), "Available", is(5), "Maintenance", is(1));
    }

    @Test
    void createsBookingWithCalculatedFee() {
        Map<String, Object> payload = Map.of(
                "slot_id", "A03",
                "vehicle_type", "Car",
                "vehicle_no", "KA03AB1234",
                "duration_hours", 2);

        String bookingId = given().contentType(ContentType.JSON)
                .body(payload)
                .when().post("/api/bookings")
                .then().statusCode(201)
                .body("booking.amount", is(100))
                .extract().path("booking.booking_id");

        given().pathParam("id", bookingId)
                .when().get("/api/bookings/{id}")
                .then().statusCode(200)
                .body("booking_id", is(bookingId), "status", is("Confirmed"));
    }

    @Test
    void rejectsInvalidAndConflictingBookings() {
        given().contentType(ContentType.JSON)
                .body(Map.of("slot_id", "A01", "vehicle_type", "Car",
                        "vehicle_no", "123", "duration_hours", 1))
                .when().post("/api/bookings")
                .then().statusCode(400).body("code", is("INVALID_VEHICLE_NO"));

        given().contentType(ContentType.JSON)
                .body(Map.of("slot_id", "A02", "vehicle_type", "Car",
                        "vehicle_no", "KA03AB1234", "duration_hours", 1))
                .when().post("/api/bookings")
                .then().statusCode(409).body("code", is("SLOT_CONFLICT"));
    }

    @Test
    void cancelsBookingAndReleasesSlot() {
        Map<String, Object> payload = Map.of(
                "slot_id", "A03", "vehicle_type", "Car",
                "vehicle_no", "KA03AB1234", "duration_hours", 2);
        String bookingId = given().contentType(ContentType.JSON).body(payload)
                .when().post("/api/bookings").then().statusCode(201)
                .extract().path("booking.booking_id");

        given().pathParam("id", bookingId)
                .when().delete("/api/bookings/{id}")
                .then().statusCode(200)
                .body("booking.status", is("Cancelled"), "slot_status_after_cancel", is("Available"));

        given().pathParam("id", bookingId)
                .when().delete("/api/bookings/{id}")
                .then().statusCode(409).body("code", is("ALREADY_CANCELLED"));

        given().pathParam("id", bookingId)
                .when().get("/api/bookings/{id}")
                .then().statusCode(200).body("booking_id", matchesPattern("PE-\\d+"));
    }
}
