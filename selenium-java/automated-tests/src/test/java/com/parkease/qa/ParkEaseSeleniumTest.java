package com.parkease.qa;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.time.Duration;
import java.util.List;
import java.util.stream.Collectors;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.support.ui.Select;
import org.openqa.selenium.support.ui.WebDriverWait;

public class ParkEaseSeleniumTest {

    private static final String BASE = "http://127.0.0.1:5000";

    private ChromeDriver driver;
    private WebDriverWait wait;

    @BeforeEach
    void setUp() throws Exception {
        resetDatabase();
        ChromeOptions options = new ChromeOptions();
        options.addArguments("--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--window-size=1440,1000");
        for (int attempt = 1; attempt <= 3; attempt++) {
            try {
                driver = new ChromeDriver(options);
                break;
            } catch (Exception exception) {
                if (attempt == 3) {
                    throw exception;
                }
                Thread.sleep(1500);
            }
        }
        wait = new WebDriverWait(driver, Duration.ofSeconds(25));
    }

    @AfterEach
    void tearDown() {
        if (driver != null) {
            driver.quit();
        }
    }

    private void resetDatabase() throws Exception {
        HttpRequest request = HttpRequest.newBuilder(URI.create(BASE + "/api/test/reset"))
                .POST(HttpRequest.BodyPublishers.noBody())
                .build();
        HttpResponse<String> response = HttpClient.newHttpClient()
                .send(request, HttpResponse.BodyHandlers.ofString());
        assertEquals(200, response.statusCode(), "Test data reset must succeed");
    }

    private void saveScreenshot(String filename) {
        try {
            Path directory = Paths.get(System.getProperty("user.dir"), "..", "..", "screenshots").normalize();
            Files.createDirectories(directory);
            Path source = driver.getScreenshotAs(org.openqa.selenium.OutputType.FILE).toPath();
            Files.copy(source, directory.resolve(filename), StandardCopyOption.REPLACE_EXISTING);
        } catch (Exception exception) {
            System.out.println("Screenshot skipped: " + exception.getMessage());
        }
    }

    private boolean hasSlotStatus(WebDriver currentDriver, String slotId, String status) {
        try {
            return currentDriver.findElement(By.id(slotId))
                    .getAttribute("class").contains("status-" + status);
        } catch (Exception exception) {
            return false;
        }
    }

    private boolean hasText(WebDriver currentDriver, By locator, String text) {
        try {
            return currentDriver.findElement(locator).getText().equals(text);
        } catch (Exception exception) {
            return false;
        }
    }

    @Test
    void dashboardLoadsWithStatisticsAndSlots() {
        driver.get(BASE + "/");
        wait.until(driver -> driver.findElement(By.id("slot-grid")));
        assertEquals("8", driver.findElement(By.id("stat-total")).getText());
        assertEquals("5", driver.findElement(By.id("stat-available")).getText());
        assertEquals("1", driver.findElement(By.id("stat-reserved")).getText());
        assertEquals("1", driver.findElement(By.id("stat-occupied")).getText());
        assertEquals("1", driver.findElement(By.id("stat-maintenance")).getText());
        assertEquals(8, driver.findElements(By.cssSelector("#slot-grid article.slot-card")).size());
        saveScreenshot("dashboard.png");
    }

    @Test
    void filtersShowOnlyAvailableBikeSlots() {
        driver.get(BASE + "/");
        wait.until(driver -> driver.findElement(By.id("filter-vehicle-type")));
        new Select(driver.findElement(By.id("filter-vehicle-type"))).selectByValue("Bike");
        new Select(driver.findElement(By.id("filter-status"))).selectByValue("Available");
        driver.findElement(By.id("apply-filters")).click();

        wait.until(driver -> driver.findElements(By.cssSelector("#slot-grid article.slot-card")).size() == 3);
        List<String> ids = driver.findElements(By.cssSelector("#slot-grid article.slot-card"))
                .stream().map(card -> card.getAttribute("id")).collect(Collectors.toList());
        assertTrue(ids.contains("slot-B02"));
        assertTrue(ids.contains("slot-B03"));
        assertTrue(ids.contains("slot-B04"));
    }

    @Test
    void emptyVehicleNumberShowsValidationError() {
        driver.get(BASE + "/");
        wait.until(driver -> driver.findElement(By.id("book-A01"))).click();
        wait.until(driver -> driver.findElement(By.id("booking-modal")).isDisplayed());
        driver.findElement(By.id("submit-booking")).click();
        WebElement error = wait.until(driver ->
                driver.findElement(By.id("booking-error")).isDisplayed()
                        ? driver.findElement(By.id("booking-error")) : null);
        assertTrue(error.getText().contains("valid registration"));
        assertTrue(driver.findElement(By.id("booking-modal")).isDisplayed());
    }

    @Test
    void booksSlotThenCancelsAndReleasesIt() {
        driver.get(BASE + "/");
        wait.until(driver -> driver.findElement(By.id("book-A03"))).click();
        wait.until(driver -> driver.findElement(By.id("booking-modal")).isDisplayed());
        driver.findElement(By.id("modal-vehicle-no")).sendKeys("KA03AB1234");
        driver.findElement(By.id("modal-duration")).clear();
        driver.findElement(By.id("modal-duration")).sendKeys("2");
        driver.findElement(By.id("submit-booking")).click();

        wait.until(driver -> driver.findElement(By.id("booking-confirmation")).isDisplayed());
        String bookingId = driver.findElement(By.id("booking-id")).getText();
        assertTrue(bookingId.matches("PE-\\d+"), "Booking ID must have format PE-<number>");
        saveScreenshot("booking-confirmation.png");

        wait.until(driver -> hasSlotStatus(driver, "slot-A03", "Reserved"));
        assertEquals("4", driver.findElement(By.id("stat-available")).getText());

        driver.get(BASE + "/bookings");
        wait.until(driver -> driver.findElement(By.id("row-" + bookingId)).isDisplayed());
        assertEquals("Confirmed", driver.findElement(By.cssSelector("#row-" + bookingId + " .badge")).getText());

        driver.findElement(By.id("cancel-" + bookingId)).click();
        wait.until(driver -> hasText(driver, By.cssSelector("#row-" + bookingId + " .badge"), "Cancelled"));
        saveScreenshot("bookings-after-cancel.png");

        driver.get(BASE + "/");
        wait.until(driver -> hasSlotStatus(driver, "slot-A03", "Available"));
        assertEquals("5", driver.findElement(By.id("stat-available")).getText());
    }

    @Test
    void adminCanMarkSlotAsMaintenance() {
        driver.get(BASE + "/admin");
        wait.until(driver -> driver.findElement(By.id("status-B02")));
        new Select(driver.findElement(By.id("status-B02"))).selectByValue("Maintenance");
        driver.findElement(By.id("save-B02")).click();
        wait.until(driver -> hasText(driver, By.cssSelector("#admin-row-B02 .badge"), "Maintenance"));

        driver.get(BASE + "/");
        wait.until(driver -> hasSlotStatus(driver, "slot-B02", "Maintenance"));
        assertTrue(!driver.findElement(By.id("book-B02")).isEnabled(),
                "Maintenance slot must not offer a working Book button");
    }
}
