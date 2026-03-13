# LESSON 05: Functions
#
# Functions are the unit of reuse in test automation. Every time you copy-paste
# a block of code into a second test, you're creating a maintenance problem:
# change the behavior in one place and you may forget to change it in the other.
# Functions solve that by giving a block a name you can call from anywhere.
#
# In QA automation, functions represent actions ("click the login button"),
# assertions ("verify the response contains an error key"), and utilities
# ("build this URL from parts"). Well-named functions also make test code
# read almost like a specification.
#
# This lesson covers: def, parameters, return values, default parameters,
# keyword arguments, *args, **kwargs, and docstrings.

# --- BASIC FUNCTION ---

def navigate_to(url):
    """Simulate navigating the browser to a URL."""
    print(f"  Navigating to: {url}")

navigate_to("https://staging.myapp.com/login")

# --- RETURN VALUES ---

def get_page_title(url):
    """Return a simulated page title for the given URL."""
    titles = {
        "/login":     "Sign In  -  MyApp",
        "/dashboard": "Dashboard  -  MyApp",
        "/settings":  "Settings  -  MyApp",
    }
    path = url.split(".com")[-1] if ".com" in url else url
    return titles.get(path, "Unknown Page")

title = get_page_title("https://staging.myapp.com/dashboard")
print(title)   # Dashboard  -  MyApp

# --- DEFAULT PARAMETERS ---
# Defaults let callers omit arguments they don't need to override.

def wait_for_element(selector, timeout=10, poll_interval=0.5):
    """
    Wait for a CSS selector to become visible.
    Returns True if found within timeout, False otherwise.
    """
    # Simulation: elements starting with '#' are "found" immediately
    found = selector.startswith("#")
    status = "found" if found else "timeout"
    print(f"  wait_for_element('{selector}', timeout={timeout}s) -> {status}")
    return found

wait_for_element("#submit-btn")              # uses defaults
wait_for_element(".spinner", timeout=5)      # override timeout only
wait_for_element("[data-testid='modal']", timeout=15, poll_interval=1.0)

# --- KEYWORD ARGUMENTS ---
# Keyword args make call sites self-documenting and order-independent.

def assert_status(actual, expected=200, message=""):
    """Assert that actual status equals expected. Raises on mismatch."""
    if actual != expected:
        detail = f"  -  {message}" if message else ""
        raise AssertionError(
            f"Status mismatch: expected {expected}, got {actual}{detail}"
        )
    print(f"  assert_status: OK ({actual})")

assert_status(200)
assert_status(actual=201, expected=201, message="POST /api/users")
try:
    assert_status(actual=404, expected=200, message="GET /api/profile")
except AssertionError as e:
    print(f"  Caught: {e}")

# --- *ARGS ---
# *args collects extra positional arguments into a tuple.

def run_all(*test_functions):
    """
    Accept any number of test callables and run them in order.
    Reports pass/fail for each.
    """
    passed = failed = 0
    for fn in test_functions:
        try:
            fn()
            print(f"  PASS  {fn.__name__}")
            passed += 1
        except Exception as e:
            print(f"  FAIL  {fn.__name__}: {e}")
            failed += 1
    print(f"  Summary: {passed} passed, {failed} failed")

def test_homepage_loads():
    assert True   # simulated pass

def test_login_form_visible():
    assert True   # simulated pass

def test_invalid_login_shows_error():
    raise AssertionError("Error message not displayed")   # simulated fail

print("\nRunning test suite:")
run_all(test_homepage_loads, test_login_form_visible, test_invalid_login_shows_error)

# --- **KWARGS ---
# **kwargs collects extra keyword arguments into a dict.

def build_request(method, url, **kwargs):
    """
    Build a request descriptor dict.
    Any extra keyword args are added to the request (headers, body, timeout, etc.)
    """
    request = {"method": method.upper(), "url": url}
    request.update(kwargs)
    return request

req = build_request(
    "POST",
    "https://api.example.com/login",
    headers={"Content-Type": "application/json"},
    body={"username": "admin", "password": "pass"},
    timeout=30,
)
for key, value in req.items():
    print(f"  {key}: {value}")

# --- DOCSTRINGS ---
# Every public helper should have a docstring explaining what it does,
# its parameters, and what it returns. This shows up in IDEs and help().

def build_url(base, path, **params):
    """
    Build a full URL from a base, a path, and optional query parameters.

    Args:
        base (str):    Base URL, e.g. "https://api.example.com"
        path (str):    Endpoint path, e.g. "/v1/users"
        **params:      Optional query string key=value pairs

    Returns:
        str: The fully assembled URL.

    Example:
        build_url("https://api.example.com", "/users", page=2, limit=10)
        # "https://api.example.com/users?page=2&limit=10"
    """
    url = f"{base.rstrip('/')}/{path.lstrip('/')}"
    if params:
        query = "&".join(f"{k}={v}" for k, v in params.items())
        url = f"{url}?{query}"
    return url

print("\nURL builder:")
print(build_url("https://api.example.com", "/v1/users"))
print(build_url("https://api.example.com", "/v1/users", page=2, limit=10))
print(build_url("https://staging.myapp.com/", "/api/search", q="python", sort="date"))

# --- PRACTICAL EXAMPLE: Reusable Test Helper Library ---
# A small collection of helper functions that any test can import and call.

print("\n--- Helper Library Demo ---")

def assert_contains(actual, expected_substring, message=""):
    """Assert that expected_substring appears in actual."""
    if expected_substring not in str(actual):
        detail = f"  -  {message}" if message else ""
        raise AssertionError(
            f"Expected '{expected_substring}' in '{actual}'{detail}"
        )
    print(f"  assert_contains: OK ('{expected_substring}' found)")

def assert_equals(actual, expected, message=""):
    """Assert that actual equals expected."""
    if actual != expected:
        detail = f"  -  {message}" if message else ""
        raise AssertionError(
            f"Expected {expected!r}, got {actual!r}{detail}"
        )
    print(f"  assert_equals: OK ({actual!r})")

def assert_response_ok(status_code, body=None, required_keys=()):
    """
    Assert a successful API response: status 200 and all required_keys present.

    Args:
        status_code (int):       HTTP status code from the response.
        body (dict, optional):   Parsed response body.
        required_keys (tuple):   Keys that must exist in body.
    """
    assert_status(status_code, expected=200, message="assert_response_ok")
    if body is not None and required_keys:
        for key in required_keys:
            if key not in body:
                raise AssertionError(f"Response body missing required key: '{key}'")
        print(f"  assert_response_ok: all required keys present {list(required_keys)}")

# Simulate running a login test using the helpers
response_status = 200
response_body = {"token": "abc123", "user_id": 42, "role": "admin"}

assert_status(response_status)
assert_equals(response_body["role"], "admin", message="POST /api/login role check")
assert_contains(response_body["token"], "abc", message="token format")
assert_response_ok(200, response_body, required_keys=("token", "user_id", "role"))

# EXERCISES:
# 1. Write login(username, password, base_url="https://staging.myapp.com") that
#    builds the correct URL with build_url(), prints the simulated request, and
#    returns a dict with status_code (int) and body (dict).
#
# 2. Write run_with_retry(fn, retries=3) using *args/**kwargs so fn can be any
#    callable with any signature. It should retry on exception, printing which
#    attempt number it's on, and re-raise the last exception if all retries fail.
#
# 3. Write a function report_results(*results) that accepts any number of
#    (test_name, passed) tuples, counts pass/fail totals, prints a summary table,
#    and returns a dict {"passed": n, "failed": n, "total": n}.
