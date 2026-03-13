# LESSON 09: File I/O
#
# Test automation produces and consumes files constantly: test data lives in CSVs,
# configuration lives in JSON files, results get written to reports, and debugging
# information goes to log files. Python's built-in file I/O tools handle all of
# these without any external libraries.
#
# The `with` statement (context manager) is the safe way to open files  -  it
# guarantees the file is closed even if an exception is raised, so you never
# leak file handles. This is the same guarantee that `finally` provides, but
# expressed more cleanly.
#
# This lesson covers: open() with w/a/r modes, the with statement, csv.writer
# and csv.DictReader, json.dump and json.load, and a write_test_report() function
# that creates both CSV and JSON output files.

import csv
import json
import os

# --- WRITING TEXT FILES ---

log_path = "test_run.log"

# "w"  -  write mode (creates or overwrites)
with open(log_path, "w") as f:
    f.write("Test Run Log\n")
    f.write("=" * 40 + "\n")
    f.write("Suite: Login Tests\n")

print(f"Created: {log_path}")

# "a"  -  append mode (adds to existing file, creates if absent)
log_entries = [
    "[PASS] test_homepage_loads    0.34s",
    "[PASS] test_login_valid       1.20s",
    "[FAIL] test_login_invalid     0.55s  -  expected 401 got 200",
    "[PASS] test_logout            0.81s",
]

with open(log_path, "a") as f:
    for entry in log_entries:
        f.write(entry + "\n")

print(f"Appended {len(log_entries)} log entries")

# --- READING TEXT FILES ---

# "r"  -  read mode (default)
with open(log_path, "r") as f:
    content = f.read()
print(f"\n--- {log_path} ---")
print(content)

# Read line by line  -  memory efficient for large files
with open(log_path, "r") as f:
    for i, line in enumerate(f, start=1):
        line = line.rstrip("\n")
        if "[FAIL]" in line:
            print(f"Line {i} is a failure: {line}")

# readlines() returns a list of all lines
with open(log_path, "r") as f:
    lines = f.readlines()
print(f"Total lines in log: {len(lines)}")

# --- CSV WRITING ---

csv_path = "test_results.csv"

test_results = [
    {"test_name": "test_homepage_loads",    "status": "PASS", "duration": 0.34, "error": ""},
    {"test_name": "test_login_valid",       "status": "PASS", "duration": 1.20, "error": ""},
    {"test_name": "test_login_invalid",     "status": "FAIL", "duration": 0.55,
     "error": "Expected 401 got 200"},
    {"test_name": "test_password_reset",    "status": "PASS", "duration": 2.10, "error": ""},
    {"test_name": "test_logout",            "status": "PASS", "duration": 0.81, "error": ""},
]

fieldnames = ["test_name", "status", "duration", "error"]

# csv.DictWriter  -  write dicts as rows; header written once
with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(test_results)

print(f"Wrote CSV: {csv_path}")

# csv.writer  -  lower-level, write lists as rows
summary_path = "test_summary.csv"
with open(summary_path, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["metric", "value"])
    writer.writerow(["total", len(test_results)])
    writer.writerow(["passed", sum(1 for r in test_results if r["status"] == "PASS")])
    writer.writerow(["failed", sum(1 for r in test_results if r["status"] == "FAIL")])

# --- CSV READING ---

print("\n--- Reading test_results.csv ---")
with open(csv_path, "r", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        status_marker = "[PASS]" if row["status"] == "PASS" else "[FAIL]"
        print(f"  {status_marker} {row['test_name']:<35s} {row['duration']}s")

# --- JSON WRITING ---

json_path = "test_report.json"

report = {
    "suite":     "Login Tests",
    "run_id":    "run-2024-01-15-001",
    "timestamp": "2024-01-15T09:35:00Z",
    "summary": {
        "total":    len(test_results),
        "passed":   sum(1 for r in test_results if r["status"] == "PASS"),
        "failed":   sum(1 for r in test_results if r["status"] == "FAIL"),
        "duration": sum(r["duration"] for r in test_results),
    },
    "results": test_results,
}

with open(json_path, "w") as f:
    json.dump(report, f, indent=2)

print(f"\nWrote JSON report: {json_path}")

# --- JSON READING ---

with open(json_path, "r") as f:
    loaded = json.load(f)

print(f"Run ID:   {loaded['run_id']}")
print(f"Suite:    {loaded['suite']}")
summary = loaded["summary"]
print(f"Results:  {summary['passed']}/{summary['total']} passed in {summary['duration']:.2f}s")

# json.loads / json.dumps  -  for strings (e.g., API response bodies)
api_body = '{"token": "abc123", "user_id": 42, "role": "admin"}'
parsed = json.loads(api_body)
print(f"\nParsed token: {parsed['token']}")

back_to_string = json.dumps(parsed, indent=2)
print(f"Re-serialised:\n{back_to_string}")

# --- PRACTICAL EXAMPLE: write_test_report() ---

print("\n--- write_test_report() ---")

def write_test_report(results, run_id, output_dir="."):
    """
    Write a test run report as both CSV and JSON files.

    Args:
        results (list[dict]):  Each dict has keys: test_name, status, duration, error.
        run_id  (str):         Unique identifier for this test run.
        output_dir (str):      Directory to write output files into.

    Returns:
        dict: Paths to the written files {"csv": path, "json": path}.
    """
    csv_out  = os.path.join(output_dir, f"report_{run_id}.csv")
    json_out = os.path.join(output_dir, f"report_{run_id}.json")

    passed  = sum(1 for r in results if r["status"] == "PASS")
    failed  = len(results) - passed
    total_d = round(sum(r["duration"] for r in results), 3)

    # Write CSV
    try:
        with open(csv_out, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["test_name", "status", "duration", "error"])
            writer.writeheader()
            writer.writerows(results)
        print(f"  CSV written:  {csv_out}")
    except OSError as e:
        print(f"  Failed to write CSV: {e}")
        csv_out = None

    # Write JSON
    try:
        report_data = {
            "run_id": run_id,
            "summary": {"passed": passed, "failed": failed, "total": len(results),
                        "duration": total_d},
            "results": results,
        }
        with open(json_out, "w") as f:
            json.dump(report_data, f, indent=2)
        print(f"  JSON written: {json_out}")
    except OSError as e:
        print(f"  Failed to write JSON: {e}")
        json_out = None

    return {"csv": csv_out, "json": json_out}

paths = write_test_report(test_results, run_id="run-001")
print(f"  Output files: {paths}")

# --- CLEANUP ---
# Remove the temp files this lesson created so the directory stays clean.

temp_files = [log_path, csv_path, summary_path, json_path,
              paths.get("csv"), paths.get("json")]

for path in temp_files:
    if path and os.path.exists(path):
        try:
            os.remove(path)
        except OSError:
            pass   # best-effort cleanup

print("\nTemp files cleaned up.")

# EXERCISES:
# 1. Write a function read_test_data(csv_path) that uses csv.DictReader to
#    load test input rows from a CSV file. Each row should have columns:
#    username, password, expected_status. Return a list of dicts.
#    Handle FileNotFoundError gracefully and return an empty list.
#
# 2. Write append_log(log_path, level, message) that opens the file in append
#    mode and writes a timestamped line: "[2024-01-15T09:32:11] [INFO] message\n".
#    Use a fixed timestamp string for now (datetime is covered in lesson 11).
#
# 3. Write a function load_config(path) that reads a JSON file and merges it
#    with a hardcoded DEFAULTS dict, so missing keys fall back to the default.
#    Use the | operator (Python 3.9+) or {**defaults, **loaded} for merging.
