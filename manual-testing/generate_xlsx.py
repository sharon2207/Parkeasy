import json
import os
import re
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANUAL = os.path.join(ROOT, "manual-testing")


def markdown_table(path):
    rows = []
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line.startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", cell) for cell in cells):
                continue
            rows.append(cells)
    if not rows:
        return []
    return rows[1:], rows[0]


def write_sheet(filename, headers, rows, widths=None, title="Sheet1"):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = title
    sheet.append(headers)
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="16794C")
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    for row in rows:
        if isinstance(row, dict):
            sheet.append([row.get(header, "") for header in headers])
        else:
            sheet.append(row)
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for index, header in enumerate(headers, start=1):
        width = (widths or {}).get(header, min(max(len(header) + 4, 16), 45))
        sheet.column_dimensions[get_column_letter(index)].width = width
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    workbook.save(filename)


def main():
    scenario_rows, _ = markdown_table(os.path.join(MANUAL, "test-scenarios.md"))
    case_rows, case_header = markdown_table(os.path.join(MANUAL, "test-cases.md"))
    bug_rows, _ = markdown_table(os.path.join(MANUAL, "bug-reports.md"))

    expected_by_id = {}
    for row in case_rows:
        if row and re.fullmatch(r"TC-\d+", row[0]):
            expected_by_id[row[0]] = row[5] if len(row) > 5 else ""

    with open(os.path.join(MANUAL, "execution_results.json"), "r", encoding="utf-8") as handle:
        results = json.load(handle)

    execution_rows = []
    for result in results:
        execution_rows.append({
            "TC ID": result["tc_id"],
            "Layer": result["layer"],
            "Expected Result": expected_by_id.get(result["tc_id"], "See test cases"),
            "Actual Result": result["actual"],
            "Status": result["status"],
            "Evidence": result["evidence"],
            "Executed At": result["executed_at"],
        })

    write_sheet(
        os.path.join(MANUAL, "test-scenarios.xlsx"),
        ["Scenario ID", "Module", "Scenario", "Type"],
        scenario_rows,
        {"Scenario": 55},
        "Scenarios",
    )
    write_sheet(
        os.path.join(MANUAL, "test-cases.xlsx"),
        case_header,
        case_rows,
        {"Steps": 45, "Expected Result": 45, "Precondition": 28, "Scenario": 28},
        "Test Cases",
    )
    write_sheet(
        os.path.join(MANUAL, "bug-reports.xlsx"),
        ["Bug ID", "Severity", "Title", "Steps to reproduce", "Expected", "Actual", "Impact", "Status"],
        bug_rows,
        {"Title": 40, "Steps to reproduce": 45, "Expected": 35, "Actual": 35, "Impact": 35},
        "Defects",
    )
    write_sheet(
        os.path.join(MANUAL, "test-execution-report.xlsx"),
        ["TC ID", "Layer", "Expected Result", "Actual Result", "Status", "Evidence", "Executed At"],
        execution_rows,
        {"Expected Result": 45, "Actual Result": 45, "Evidence": 32},
        "Execution Report",
    )

    passed = sum(1 for r in results if r["status"] == "Pass")
    failed = sum(1 for r in results if r["status"] == "Fail")
    pending = sum(1 for r in results if r["status"] == "Pending")
    lines = [
        "# ParkEase — Test Execution Report",
        "",
        f"Generated: {datetime.now().isoformat(timespec='seconds')}",
        f"Environment: http://127.0.0.1:5000 · Chrome for UI tests",
        "",
        f"**Summary:** {len(results)} cases recorded · {passed} passed · {failed} failed · {pending} pending",
        "",
        "| TC ID | Layer | Actual Result | Status | Evidence |",
        "| --- | --- | --- | --- | --- |",
    ]
    for result in results:
        lines.append(
            f"| {result['tc_id']} | {result['layer']} | {result['actual']} | {result['status']} | {result['evidence']} |"
        )
    with open(os.path.join(MANUAL, "test-execution-report.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")

    print(f"Reports generated: {len(results)} execution rows, {passed} pass, {failed} fail, {pending} pending")


if __name__ == "__main__":
    main()
