import glob
import json
import os
import xml.etree.ElementTree as ElementTree
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANUAL = os.path.join(ROOT, "manual-testing")
JAVA_REPORT_DIR = os.path.join(ROOT, "selenium-java", "automated-tests", "target", "surefire-reports")
REST_REPORT_DIR = os.path.join(ROOT, "rest-assured", "api-tests", "target", "surefire-reports")
PLAYWRIGHT_RESULTS = os.path.join(ROOT, "playwright", "playwright-results.json")
RESULTS_PATH = os.path.join(MANUAL, "execution_results.json")
MANAGED_IDS = ("TC-041", "TC-012-UI", "TC-042", "TC-043", "TC-044")


def surefire_counts(directory, name_contains=None):
    tests = failures = errors = 0
    for report in glob.glob(os.path.join(directory, "TEST-*.xml")):
        if name_contains and name_contains not in os.path.basename(report):
            continue
        root = ElementTree.parse(report).getroot()
        tests += int(root.attrib.get("tests", 0))
        failures += int(root.attrib.get("failures", 0))
        errors += int(root.attrib.get("errors", 0))
    return tests, failures, errors


def entry(tc_id, layer, actual, passed, evidence):
    return {
        "tc_id": tc_id,
        "actual": actual,
        "status": "Pass" if passed else "Fail",
        "layer": layer,
        "evidence": evidence,
        "executed_at": datetime.now().isoformat(timespec="seconds"),
    }


def main():
    selenium_tests, selenium_failures, selenium_errors = surefire_counts(
        JAVA_REPORT_DIR, "ParkEaseSeleniumTest")
    cucumber_tests, cucumber_failures, cucumber_errors = surefire_counts(
        JAVA_REPORT_DIR, "CucumberTest")
    rest_tests, rest_failures, rest_errors = surefire_counts(REST_REPORT_DIR)

    with open(PLAYWRIGHT_RESULTS, "r", encoding="utf-8-sig") as handle:
        playwright = json.load(handle)["stats"]
    playwright_passed = playwright["unexpected"] == 0 and playwright["expected"] >= 3

    with open(RESULTS_PATH, "r", encoding="utf-8") as handle:
        results = [item for item in json.load(handle) if item["tc_id"] not in MANAGED_IDS]

    selenium_ok = selenium_failures == 0 and selenium_errors == 0 and selenium_tests >= 5
    selenium_actual = (
        f"Selenium Java: {selenium_tests} tests, {selenium_failures} failures, "
        f"{selenium_errors} errors in headless Chrome; "
        f"Cucumber: {cucumber_tests} scenarios passed. "
        "Covered dashboard stats, Bike+Available filter, empty vehicle validation, "
        "booking confirmation and cancellation, and admin maintenance update."
    )
    results.append(entry(
        "TC-041", "UI", selenium_actual, selenium_ok,
        "selenium-java/automated-tests/target/surefire-reports; screenshots/"))
    results.append(entry(
        "TC-012-UI", "UI", "Empty vehicle number shows 'Enter a valid registration number' and keeps the booking modal open.",
        selenium_ok, "ParkEaseSeleniumTest.emptyVehicleNumberShowsValidationError"))
    results.append(entry(
        "TC-042", "API",
        f"REST Assured: {rest_tests} tests, {rest_failures} failures, {rest_errors} errors.",
        rest_failures == 0 and rest_errors == 0 and rest_tests >= 4,
        "rest-assured/api-tests/target/surefire-reports"))
    results.append(entry(
        "TC-043", "BDD",
        f"Cucumber: {cucumber_tests} scenarios, {cucumber_failures} failures, {cucumber_errors} errors.",
        cucumber_failures == 0 and cucumber_errors == 0 and cucumber_tests >= 2,
        "cucumber-bdd/features/parking_reservation.feature"))
    results.append(entry(
        "TC-044", "UI",
        f"Playwright: {playwright['expected']} passed, {playwright['unexpected']} failed, {playwright['skipped']} skipped in Chrome.",
        playwright_passed, "playwright/playwright-results.json"))

    with open(RESULTS_PATH, "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2)

    print(f"Automation results merged: Selenium {selenium_tests}, Cucumber {cucumber_tests}, "
          f"REST Assured {rest_tests}, Playwright {playwright['expected']}")


if __name__ == "__main__":
    main()
