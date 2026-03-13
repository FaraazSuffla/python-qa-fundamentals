# LESSON 15: List Comprehensions
#
# A list comprehension is a concise way to build a list from an iterable  - 
# filtering, transforming, or both  -  in a single readable expression.
# Python also has dict and set comprehensions that follow the same syntax.
#
# In QA automation, comprehensions replace many common loop patterns:
#   - Filter a result set to only the failures: [r for r in results if not r["passed"]]
#   - Extract one field from every record: [r["name"] for r in results]
#   - Build a lookup dict from a list: {r["id"]: r["status"] for r in results}
#   - Produce a test matrix: [(b, e) for b in browsers for e in envs]
#
# Comprehensions are more readable than equivalent for-loops for simple
# transformations, but a regular loop is better when the logic is complex.
# Knowing which to use is part of writing clean automation code.
#
# This lesson covers: basic comprehension, filtered comprehension, transform +
# filter, dict comprehension, set comprehension, nested comprehension, generator
# expressions, and when NOT to use comprehensions.

# --- BASIC LIST COMPREHENSION ---
# [expression for item in iterable]

endpoints = ["/login", "/dashboard", "/profile", "/settings", "/logout"]

# Equivalent for-loop:
#   full_urls = []
#   for ep in endpoints:
#       full_urls.append("https://staging.myapp.com" + ep)
full_urls = ["https://staging.myapp.com" + ep for ep in endpoints]
print("Full URLs:")
for url in full_urls:
    print(f"  {url}")

# Transform: extract the path segment after the last /
page_names = [ep.lstrip("/") for ep in endpoints]
print(f"\nPage names: {page_names}")

# --- FILTERED COMPREHENSION ---
# [expression for item in iterable if condition]

status_codes = [200, 404, 200, 500, 201, 404, 503, 200, 401, 200]

failures = [s for s in status_codes if s >= 400]
successes = [s for s in status_codes if s < 400]
server_errors = [s for s in status_codes if s >= 500]

print(f"\nAll codes:     {status_codes}")
print(f"Failures (4xx/5xx): {failures}")
print(f"Successes (2xx):    {successes}")
print(f"Server errors (5xx): {server_errors}")

# Filter test results to only failures
test_results = [
    {"name": "test_login_valid",    "status": "PASS", "duration": 1.20},
    {"name": "test_login_invalid",  "status": "FAIL", "duration": 0.55},
    {"name": "test_dashboard_load", "status": "PASS", "duration": 0.80},
    {"name": "test_password_reset", "status": "FAIL", "duration": 2.10},
    {"name": "test_logout",         "status": "PASS", "duration": 0.45},
    {"name": "test_profile_update", "status": "PASS", "duration": 1.65},
]

failed_tests  = [r for r in test_results if r["status"] == "FAIL"]
slow_tests    = [r for r in test_results if r["duration"] > 1.0]
slow_failures = [r for r in test_results if r["status"] == "FAIL" and r["duration"] > 1.0]

print(f"\nFailed tests:  {[r['name'] for r in failed_tests]}")
print(f"Slow tests:    {[r['name'] for r in slow_tests]}")
print(f"Slow failures: {[r['name'] for r in slow_failures]}")

# --- TRANSFORM + FILTER ---

# Extract just the names of passed tests
passed_names = [r["name"] for r in test_results if r["status"] == "PASS"]
print(f"\nPassed names: {passed_names}")

# Build a list of formatted report lines for failed tests only
failure_lines = [
    f"FAIL | {r['name']:<30s} | {r['duration']:.2f}s"
    for r in test_results
    if r["status"] == "FAIL"
]
print("\nFailure lines:")
for line in failure_lines:
    print(f"  {line}")

# Normalize browser names from mixed-case user input
raw_input = ["  Chromium  ", "FIREFOX", "WebKit", " chromium"]
browsers = list(dict.fromkeys(b.strip().lower() for b in raw_input))   # deduplicate + clean
print(f"\nNormalized browsers: {browsers}")

# --- DICT COMPREHENSION ---
# {key_expression: value_expression for item in iterable [if condition]}

# Build a status lookup: {test_name: status}
status_lookup = {r["name"]: r["status"] for r in test_results}
print(f"\nStatus lookup:")
for name, status in status_lookup.items():
    print(f"  {name}: {status}")

# Build a duration lookup: {test_name: duration}
duration_lookup = {r["name"]: r["duration"] for r in test_results}
print(f"\nAvg duration: {sum(duration_lookup.values()) / len(duration_lookup):.2f}s")

# Build a suite summary: {status: count}
from collections import Counter
status_counts = Counter(r["status"] for r in test_results)
print(f"\nStatus counts: {dict(status_counts)}")

# Flip a dict (useful for building reverse lookups)
error_codes = {400: "Bad Request", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found"}
code_by_name = {name: code for code, name in error_codes.items()}
print(f"\nReverse lookup: {'Unauthorized' in code_by_name}")
print(f"  'Unauthorized' -> {code_by_name['Unauthorized']}")

# Filter a config dict to only the keys you need
full_config = {
    "base_url": "https://staging.myapp.com",
    "browser":  "chromium",
    "headless": True,
    "timeout":  30,
    "db_host":  "db.internal",   # not needed in UI tests
    "db_pass":  "secret",        # never log this
}
safe_config = {k: v for k, v in full_config.items() if k not in ("db_host", "db_pass")}
print(f"\nSafe config keys: {list(safe_config.keys())}")

# --- SET COMPREHENSION ---
# {expression for item in iterable}
# Sets automatically deduplicate  -  useful for collecting unique values.

all_results = [
    {"suite": "Login",     "status": "PASS"},
    {"suite": "Login",     "status": "FAIL"},
    {"suite": "Dashboard", "status": "PASS"},
    {"suite": "Settings",  "status": "PASS"},
    {"suite": "Login",     "status": "PASS"},
]

unique_suites  = {r["suite"]  for r in all_results}
unique_statuses = {r["status"] for r in all_results}
print(f"\nUnique suites:   {unique_suites}")
print(f"Unique statuses: {unique_statuses}")

# Find suites that have at least one failure
failing_suites = {r["suite"] for r in all_results if r["status"] == "FAIL"}
print(f"Failing suites:  {failing_suites}")

# --- NESTED COMPREHENSION ---
# Use for test matrices, flattening nested lists, etc.

# Cross-browser × environment matrix
browser_list = ["chromium", "firefox", "webkit"]
env_list     = ["staging", "prod"]

matrix = [(browser, env) for env in env_list for browser in browser_list]
print(f"\nTest matrix ({len(matrix)} combinations):")
for i, (b, e) in enumerate(matrix, 1):
    print(f"  [{i:02d}] browser={b:<10s} env={e}")

# Flatten a nested list of test names (list of suites, each with a list of tests)
suites = [
    ["test_login_valid", "test_login_invalid", "test_logout"],
    ["test_dashboard_load", "test_widget_render"],
    ["test_profile_update", "test_password_change"],
]
all_tests = [test for suite in suites for test in suite]
print(f"\nFlattened tests ({len(all_tests)}): {all_tests}")

# --- GENERATOR EXPRESSIONS ---
# Same syntax as list comprehensions but with ()  -  lazy evaluation.
# Use when you only need to iterate once and want to save memory.

total_duration = sum(r["duration"] for r in test_results)   # no list built
average = total_duration / len(test_results)
print(f"\nTotal duration: {total_duration:.2f}s  |  Average: {average:.2f}s")

any_failures = any(r["status"] == "FAIL" for r in test_results)
all_pass     = all(r["status"] == "PASS" for r in test_results)
print(f"Any failures: {any_failures}  |  All pass: {all_pass}")

# --- WHEN NOT TO USE COMPREHENSIONS ---
# Comprehensions are great for simple transforms. Use a regular loop when:
#   - The logic has multiple steps or branches
#   - You need to accumulate multiple values (counts, sums, separate lists)
#   - The comprehension would require nesting 3+ levels deep
#   - Side effects are involved (printing, file writes, API calls)

# BAD  -  hard to read, does two things at once
# results = [(r["name"], "PASS" if r["status"]=="PASS" else "FAIL", f"{r['duration']:.2f}s")
#            for r in test_results if r["duration"] > 0]

# GOOD  -  plain loop, easy to follow
print("\nFormatted results:")
for r in test_results:
    marker = "PASS" if r["status"] == "PASS" else "FAIL"
    sla    = " [SLOW]" if r["duration"] > 1.5 else ""
    print(f"  {marker} {r['name']:<30s} {r['duration']:.2f}s{sla}")

# --- PRACTICAL EXAMPLE: Test Result Analysis ---

print("\n--- Test Result Analysis ---")

def analyse_results(results):
    """
    Use comprehensions to produce a concise analysis of a test result list.
    Returns a summary dict.
    """
    passed   = [r for r in results if r["status"] == "PASS"]
    failed   = [r for r in results if r["status"] == "FAIL"]
    slow     = [r for r in results if r["duration"] > 1.0]
    names    = [r["name"] for r in results]
    durations = [r["duration"] for r in results]

    status_map = {r["name"]: r["status"] for r in results}
    unique_statuses = {r["status"] for r in results}

    summary = {
        "total":          len(results),
        "passed":         len(passed),
        "failed":         len(failed),
        "slow":           len(slow),
        "pass_rate":      round(len(passed) / len(results) * 100, 1),
        "avg_duration":   round(sum(durations) / len(durations), 3),
        "max_duration":   max(durations),
        "failed_names":   [r["name"] for r in failed],
        "slow_names":     [r["name"] for r in slow],
        "unique_statuses": sorted(unique_statuses),
    }
    return summary

summary = analyse_results(test_results)
print(f"  Total:      {summary['total']}")
print(f"  Passed:     {summary['passed']}  ({summary['pass_rate']}%)")
print(f"  Failed:     {summary['failed']}   -  {summary['failed_names']}")
print(f"  Slow (>1s): {summary['slow']}    -  {summary['slow_names']}")
print(f"  Avg dur:    {summary['avg_duration']}s  |  Max: {summary['max_duration']}s")

# EXERCISES:
# 1. Given a list of URL strings, write a comprehension that keeps only those
#    starting with "https://" and transforms them by appending "?tracking=test".
#    Also build a dict {url: "secure"} for the kept URLs.
#
# 2. Write build_test_matrix(browsers, environments, locales) that returns a list
#    of dicts  -  one per combination  -  each with keys "browser", "env", "locale".
#    Use a nested comprehension. Then filter to only combinations where
#    env != "prod" or browser == "chromium".
#
# 3. Rewrite the analyse_results() function to also compute a "by_status" dict
#    using a dict comprehension: {"PASS": [list of names], "FAIL": [list of names]}.
#    Hint: {s: [r["name"] for r in results if r["status"] == s] for s in unique_statuses}
