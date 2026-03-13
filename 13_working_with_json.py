# LESSON 13: Working with JSON
#
# JSON (JavaScript Object Notation) is the universal data format for APIs.
# Every REST API you test will send and receive JSON. Python's built-in `json`
# module converts between JSON strings and Python dicts/lists with two pairs
# of functions: loads/dumps (for strings) and load/dump (for files).
#
# In QA automation, JSON is used to:
#   - Parse API response bodies into dicts so you can assert on individual fields
#   - Build request payloads programmatically and serialize them before sending
#   - Store test configuration (base_url, credentials, timeouts) in a config file
#   - Write structured test reports that CI systems and dashboards can consume
#
# This lesson covers: json.loads, json.dumps, json.load, json.dump,
# pretty-printing, nested structures, schema validation, and a practical
# config-loader / report-writer pair.

import json
import os

# --- JSON.LOADS  -  STRING TO PYTHON ---
# Use loads() when you receive a JSON string (e.g., an HTTP response body).

raw_response = '{"status": 200, "body": {"token": "abc123", "user_id": 42, "role": "admin"}}'

parsed = json.loads(raw_response)
print(type(parsed))                  # <class 'dict'>
print(parsed["status"])              # 200
print(parsed["body"]["token"])       # abc123
print(parsed["body"]["user_id"])     # 42

# JSON null → Python None, JSON true/false → Python True/False
flags_json = '{"is_active": true, "is_deleted": false, "last_login": null}'
flags = json.loads(flags_json)
print(flags["is_active"])    # True
print(flags["last_login"])   # None

# JSON arrays → Python lists
users_json = '[{"id": 1, "email": "a@x.com"}, {"id": 2, "email": "b@x.com"}]'
users = json.loads(users_json)
print(f"Users: {len(users)}")
for user in users:
    print(f"  #{user['id']} {user['email']}")

# --- JSON.DUMPS  -  PYTHON TO STRING ---
# Use dumps() when you need to serialize a Python object before sending it.

payload = {
    "username": "admin@example.com",
    "password": "secret",
    "remember_me": False,
}

# Compact (for sending over the wire)
compact = json.dumps(payload)
print(f"\nCompact:  {compact}")

# Pretty-printed (for logs and debugging)
pretty = json.dumps(payload, indent=2)
print(f"Pretty:\n{pretty}")

# Sorting keys makes diffs easier to read in code review
sorted_json = json.dumps(payload, indent=2, sort_keys=True)
print(f"Sorted:\n{sorted_json}")

# Python None → JSON null, True/False → true/false (automatic)
response_data = {"error": None, "success": True, "count": 0}
print(json.dumps(response_data))   # {"error": null, "success": true, "count": 0}

# --- NESTED JSON ---

api_response = {
    "status": 200,
    "headers": {
        "content-type":  "application/json",
        "x-request-id":  "req-20240115-001",
        "x-rate-limit":  "100",
    },
    "body": {
        "user": {
            "id":       42,
            "email":    "admin@example.com",
            "role":     "admin",
            "profile": {
                "display_name": "Admin User",
                "avatar_url":   "https://cdn.example.com/avatars/42.png",
                "preferences": {
                    "theme":    "dark",
                    "language": "en",
                },
            },
        },
        "token":      "eyJhbGciOiJIUzI1NiJ9.payload.sig",
        "expires_in": 3600,
    },
}

# Deep access
display_name = api_response["body"]["user"]["profile"]["display_name"]
theme        = api_response["body"]["user"]["profile"]["preferences"]["theme"]
print(f"\n{display_name}  -  theme: {theme}")

# Safe deep access with chained .get()
lang = (api_response
        .get("body", {})
        .get("user", {})
        .get("profile", {})
        .get("preferences", {})
        .get("language", "en"))   # fallback to "en"
print(f"Language: {lang}")

# --- JSON SCHEMA VALIDATION ---
# Without a library, validate by checking key presence and types manually.

REQUIRED_RESPONSE_KEYS = ("status", "headers", "body")
REQUIRED_BODY_KEYS     = ("user", "token", "expires_in")
REQUIRED_USER_KEYS     = ("id", "email", "role")

def validate_login_response_schema(response):
    """
    Validate that a parsed login response matches the expected schema.
    Raises AssertionError with a descriptive message on the first violation.
    """
    for key in REQUIRED_RESPONSE_KEYS:
        assert key in response, f"Response missing top-level key: '{key}'"

    assert isinstance(response["status"], int) and 200 <= response["status"] < 300, \
        f"Expected 2xx status, got {response['status']}"

    body = response.get("body", {})
    for key in REQUIRED_BODY_KEYS:
        assert key in body, f"Response body missing key: '{key}'"

    user = body.get("user", {})
    for key in REQUIRED_USER_KEYS:
        assert key in user, f"User object missing key: '{key}'"

    assert isinstance(user["id"],    int),  "user.id must be int"
    assert isinstance(user["email"], str),  "user.email must be str"
    assert isinstance(user["role"],  str),  "user.role must be str"
    assert isinstance(body["expires_in"], int) and body["expires_in"] > 0, \
        "expires_in must be a positive int"

    print("  Schema validation: PASS")
    return True

validate_login_response_schema(api_response)

# Try an invalid response
try:
    validate_login_response_schema({"status": 401, "body": {"error": "Unauthorized"}})
except AssertionError as e:
    print(f"  Schema error: {e}")

# --- JSON.LOAD AND JSON.DUMP  -  FILE I/O ---

config_path = "test_config.json"
report_path = "test_report.json"

# Write a config file
default_config = {
    "base_url":    "https://staging.myapp.com",
    "browser":     "chromium",
    "headless":    True,
    "timeout":     30,
    "environment": "staging",
    "credentials": {
        "admin":  {"username": "admin@example.com",  "password": "admin_pass"},
        "editor": {"username": "editor@example.com", "password": "editor_pass"},
    },
}

with open(config_path, "w") as f:
    json.dump(default_config, f, indent=2)
print(f"\nWrote config: {config_path}")

# Read it back
with open(config_path, "r") as f:
    loaded_config = json.load(f)

print(f"base_url:  {loaded_config['base_url']}")
print(f"browser:   {loaded_config['browser']}")
print(f"admin user: {loaded_config['credentials']['admin']['username']}")

# --- PRACTICAL EXAMPLE: Config Loader and Report Writer ---

print("\n--- Config Loader ---")

DEFAULTS = {
    "base_url":    "https://staging.myapp.com",
    "browser":     "chromium",
    "headless":    True,
    "timeout":     30,
    "environment": "staging",
}

def load_config(path, defaults=None):
    """
    Load a JSON config file, merging with defaults for any missing keys.
    Returns the merged config dict.
    """
    defaults = defaults or DEFAULTS
    if not os.path.isfile(path):
        print(f"  Config not found at {path!r}  -  using defaults")
        return defaults.copy()
    try:
        with open(path, "r") as f:
            file_config = json.load(f)
        merged = {**defaults, **file_config}   # file values override defaults
        print(f"  Config loaded from {path} ({len(file_config)} keys)")
        return merged
    except json.JSONDecodeError as e:
        print(f"  Invalid JSON in {path}: {e}  -  using defaults")
        return defaults.copy()

config = load_config(config_path)
print(f"  Effective timeout: {config['timeout']}s")

print("\n--- Report Writer ---")

def write_json_report(results, run_id, path):
    """
    Write a structured test report as a JSON file.

    Args:
        results (list[dict]):  Each dict: test_name, status, duration, error.
        run_id  (str):         Unique run identifier.
        path    (str):         Output file path.
    """
    passed  = sum(1 for r in results if r.get("status") == "PASS")
    failed  = len(results) - passed
    total_d = round(sum(r.get("duration", 0) for r in results), 3)

    report = {
        "run_id":    run_id,
        "summary":   {"passed": passed, "failed": failed,
                      "total": len(results), "duration_s": total_d},
        "results":   results,
        "failures":  [r["test_name"] for r in results if r.get("status") == "FAIL"],
    }

    with open(path, "w") as f:
        json.dump(report, f, indent=2)

    print(f"  Report written: {path}")
    print(f"  {passed}/{len(results)} passed  |  {total_d}s total")
    return report

sample_results = [
    {"test_name": "test_login_valid",    "status": "PASS", "duration": 1.2, "error": None},
    {"test_name": "test_login_invalid",  "status": "FAIL", "duration": 0.5,
     "error": "Expected 401 got 200"},
    {"test_name": "test_dashboard_load", "status": "PASS", "duration": 0.8, "error": None},
]

report = write_json_report(sample_results, "run-001", report_path)

# Verify the written file round-trips correctly
with open(report_path, "r") as f:
    loaded_report = json.load(f)

assert loaded_report["summary"]["passed"] == 2
assert loaded_report["failures"] == ["test_login_invalid"]
print(f"  Round-trip verified: failures = {loaded_report['failures']}")

# Cleanup temp files
for p in [config_path, report_path]:
    if os.path.exists(p):
        os.remove(p)
print("\nTemp files cleaned up.")

# EXERCISES:
# 1. Write a function extract_all_emails(response_list) that accepts a list of
#    parsed API response dicts (each potentially having a nested user.email field)
#    and returns a flat list of all email strings found. Use .get() for safe access.
#
# 2. Write mask_sensitive_json(data, keys=("password", "token", "secret")) that
#    recursively walks a nested dict and replaces any matching key's value with "***".
#    Return the masked copy (do not modify the original).
#    Hint: use isinstance(v, dict) to detect nested dicts and recurse.
#
# 3. Write compare_json_responses(expected, actual) that walks two dicts and
#    collects a list of differences in the format "key: expected X, got Y".
#    Ignore extra keys in actual. Return the list of differences (empty = match).
