# LESSON 07: Dictionaries
#
# A dictionary maps keys to values  -  it is Python's built-in associative array
# (hash map). Lookup by key is O(1) regardless of dictionary size, which makes
# dicts the natural choice for structured data in automation.
#
# In QA automation, dicts are everywhere: API responses come back as JSON objects
# (Python dicts), request payloads are built as dicts, test configurations are
# stored as dicts, and report summaries accumulate counts in dicts.
#
# This lesson covers: dict creation, access, .get() with fallback, modifying
# entries, iterating with .items(), nested dicts, merging with | and .update(),
# and a practical API response validator.

# --- DICT CREATION ---

# Literal syntax  -  most common
config = {
    "base_url":    "https://staging.myapp.com",
    "timeout":     30,
    "browser":     "chromium",
    "headless":    True,
    "retries":     3,
    "environment": "staging",
}

# dict() constructor  -  useful when building from variables
fields = dict(username="admin@example.com", password="secret", remember_me=False)

# Empty dict, then populate
headers = {}
headers["Content-Type"] = "application/json"
headers["Accept"]       = "application/json"
headers["X-Request-Id"] = "test-run-001"

print(config)
print(headers)

# --- ACCESS AND .GET() ---

print(config["browser"])            # chromium  -  raises KeyError if missing
print(config.get("retries"))        # 3
print(config.get("proxy"))          # None  -  no KeyError for missing key
print(config.get("proxy", "none"))  # "none"  -  explicit fallback

# Use .get() when the key may legitimately be absent (optional config, sparse API data)
def get_timeout(cfg):
    return cfg.get("timeout", 10)   # default 10s if not specified

print(get_timeout(config))             # 30
print(get_timeout({"browser": "firefox"}))  # 10  -  fallback

# --- CHECKING KEY EXISTENCE ---

print("browser" in config)     # True
print("proxy"   in config)     # False
print("proxy" not in config)   # True

# --- MODIFYING DICTS ---

config["retries"] = 5           # update existing key
config["log_level"] = "INFO"    # add new key

del config["log_level"]         # remove a key
removed = config.pop("retries", None)   # pop with default avoids KeyError
print(f"Removed retries value: {removed}")

# --- ITERATING ---

print("\nAll config entries:")
for key, value in config.items():
    print(f"  {key:<15s} = {value}")

print("\nConfig keys:",   list(config.keys()))
print("Config values:", list(config.values()))

# Count status code frequencies across a test run
status_counts = {}
responses = [200, 200, 404, 200, 401, 404, 500, 200, 404]

for code in responses:
    status_counts[code] = status_counts.get(code, 0) + 1

for code, count in sorted(status_counts.items()):
    bar = "#" * count
    print(f"  {code}: {bar} ({count})")

# --- NESTED DICTS ---
# API responses are almost always nested objects.

login_response = {
    "status":  "success",
    "code":    200,
    "headers": {
        "Content-Type":  "application/json",
        "X-Rate-Limit":  "100",
        "X-Request-Id":  "req-abc123",
    },
    "body": {
        "token":   "eyJhbGciOiJIUzI1NiJ9.abc.xyz",
        "user": {
            "id":       42,
            "email":    "admin@example.com",
            "role":     "admin",
            "verified": True,
        },
        "expires_in": 3600,
    },
}

# Accessing nested values
token   = login_response["body"]["token"]
user_id = login_response["body"]["user"]["id"]
role    = login_response["body"]["user"]["role"]
ct      = login_response["headers"]["Content-Type"]
print(f"\nToken: {token[:20]}...")
print(f"User:  #{user_id}  role={role}")
print(f"Content-Type: {ct}")

# Safe nested access with chained .get()
email = login_response.get("body", {}).get("user", {}).get("email", "unknown")
print(f"Email: {email}")

# --- MERGING DICTS ---

default_headers = {"Content-Type": "application/json", "Accept": "application/json"}
auth_headers    = {"Authorization": "Bearer eyJhbGc..."}
trace_headers   = {"X-Request-Id": "run-001", "X-Trace": "abc123"}

# Python 3.9+: merge with | operator (does not modify originals)
all_headers = default_headers | auth_headers | trace_headers
print(f"\nMerged headers: {list(all_headers.keys())}")

# .update() modifies in place  -  useful when building up a request incrementally
request_headers = default_headers.copy()
request_headers.update(auth_headers)
request_headers.update({"X-Request-Id": "override-001"})
print(f"Updated headers: {request_headers['X-Request-Id']}")

# --- PRACTICAL EXAMPLE: validate_login_response() ---

print("\n--- Response Validator ---")

REQUIRED_BODY_KEYS = ("token", "user", "expires_in")
REQUIRED_USER_KEYS = ("id", "email", "role", "verified")

def validate_login_response(response):
    """
    Validate a parsed login API response dict.
    Raises AssertionError with a descriptive message on any violation.
    Returns the extracted token on success.
    """
    # Check top-level structure
    assert response.get("code") == 200, \
        f"Expected status 200, got {response.get('code')}"

    body = response.get("body", {})
    for key in REQUIRED_BODY_KEYS:
        assert key in body, f"Response body missing required key: '{key}'"

    # Check user sub-object
    user = body.get("user", {})
    for key in REQUIRED_USER_KEYS:
        assert key in user, f"User object missing required key: '{key}'"

    # Type checks
    assert isinstance(user["id"],       int),  "user.id must be an integer"
    assert isinstance(user["email"],    str),  "user.email must be a string"
    assert isinstance(user["role"],     str),  "user.role must be a string"
    assert isinstance(user["verified"], bool), "user.verified must be a boolean"
    assert isinstance(body["expires_in"], int) and body["expires_in"] > 0, \
        "expires_in must be a positive integer"

    print(f"  Response valid: user #{user['id']} ({user['email']}) role={user['role']}")
    return body["token"]

# Valid response
token = validate_login_response(login_response)
print(f"  Token: {token[:20]}...")

# Invalid response  -  missing required key
bad_response = {"code": 200, "body": {"token": "abc", "expires_in": 3600}}
try:
    validate_login_response(bad_response)
except AssertionError as e:
    print(f"  Validation failed: {e}")

# Wrong status code
error_response = {"code": 401, "body": {"error": "Invalid credentials"}}
try:
    validate_login_response(error_response)
except AssertionError as e:
    print(f"  Validation failed: {e}")

# EXERCISES:
# 1. Build a request_payload dict for a "create user" POST endpoint with fields:
#    username, email, password, role, is_active. Then write a function
#    mask_sensitive(payload, keys=("password",)) that returns a copy of the
#    dict with those values replaced by "***".
#
# 2. Write merge_configs(base, overrides) that accepts two dicts and returns
#    a new dict  -  base values are used unless the same key appears in overrides.
#    Test it by combining a default_config with an env-specific override dict.
#
# 3. Given a list of test result dicts (each with "suite", "name", "status"),
#    build a summary dict of the form {"suite_name": {"passed": n, "failed": n}}
#    using a loop and .get() with fallback. Print the summary.
