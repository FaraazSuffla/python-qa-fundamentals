# LESSON 08: Error Handling
#
# Tests that crash loudly on the first exception are less useful than tests that
# capture, log, and continue. Error handling lets you distinguish between a test
# failure (the app did something wrong) and a test error (your automation code
# broke), clean up resources even when things go wrong, and produce a structured
# report at the end instead of a stack trace.
#
# In QA automation, error handling is used to:
#   - Catch element-not-found errors and mark the step as failed (not crashed)
#   - Retry flaky network calls with backoff
#   - Ensure browser sessions and file handles are closed in `finally`
#   - Define custom exception types so callers know exactly what went wrong
#
# This lesson covers: try/except, multiple except blocks, else, finally,
# raise, custom exceptions, and a run_step() wrapper.

# --- BASIC TRY/EXCEPT ---

def parse_status_code(raw):
    """Convert a raw string to an integer HTTP status code."""
    try:
        return int(raw)
    except ValueError:
        print(f"  Could not convert '{raw}' to int  -  defaulting to 0")
        return 0

print(parse_status_code("200"))    # 200
print(parse_status_code("404"))    # 404
print(parse_status_code("N/A"))    # prints warning, returns 0

# --- MULTIPLE EXCEPT BLOCKS ---
# Catch different exception types with different handling strategies.

def load_test_config(path):
    """
    Load a JSON config file from path.
    Demonstrates catching specific exceptions separately.
    """
    try:
        with open(path, "r") as f:
            import json
            return json.load(f)
    except FileNotFoundError:
        print(f"  Config file not found: {path}")
        return {}
    except PermissionError:
        print(f"  Permission denied: {path}")
        return {}
    except Exception as e:
        # Catch-all for unexpected errors  -  log and re-raise
        print(f"  Unexpected error reading config: {e}")
        raise

result = load_test_config("nonexistent_config.json")
print(f"  Returned default: {result}")

# --- ELSE CLAUSE ---
# The else block runs only when no exception was raised.
# Use it to keep the "happy path" separate from error handling.

def assert_status_code(actual, expected):
    """Assert status code with structured output."""
    try:
        assert actual == expected
    except AssertionError:
        print(f"  FAIL | Expected {expected}, got {actual}")
        return False
    else:
        print(f"  PASS | Status {actual} as expected")
        return True

assert_status_code(200, 200)   # PASS
assert_status_code(404, 200)   # FAIL

# --- FINALLY CLAUSE ---
# The finally block always runs  -  even if an exception was raised and not caught.
# Use it to release resources: close files, quit browser sessions, remove temp files.

def run_with_cleanup(test_name):
    """Simulate a test that must clean up after itself regardless of outcome."""
    session_open = False
    try:
        print(f"  Opening browser session for: {test_name}")
        session_open = True
        # Simulate a failure for one specific test
        if "crash" in test_name:
            raise RuntimeError("Browser crashed unexpectedly")
        print(f"  Test logic ran successfully")
    except RuntimeError as e:
        print(f"  Test error caught: {e}")
    finally:
        if session_open:
            print(f"  Browser session closed (finally block)")

run_with_cleanup("test_login_valid")
print()
run_with_cleanup("test_browser_crash")

# --- RAISE ---
# Raising exceptions explicitly turns a silent wrong state into a loud failure.

def navigate_to(url):
    """Navigate to a URL. Raises ValueError for obviously bad URLs."""
    if not url:
        raise ValueError("URL cannot be empty")
    if not url.startswith(("http://", "https://")):
        raise ValueError(f"URL must start with http:// or https://, got: {url!r}")
    print(f"  Navigating to: {url}")

navigate_to("https://staging.myapp.com/login")

try:
    navigate_to("")
except ValueError as e:
    print(f"  Caught: {e}")

try:
    navigate_to("staging.myapp.com")
except ValueError as e:
    print(f"  Caught: {e}")

# Re-raise: catch, log, then let the caller handle it
def click_element(selector):
    try:
        if selector == "#missing":
            raise LookupError(f"Selector not found: {selector}")
        print(f"  Clicked: {selector}")
    except LookupError:
        print(f"  Logging failure for selector: {selector}")
        raise   # re-raise the original exception

try:
    click_element("#submit-btn")
    click_element("#missing")
except LookupError as e:
    print(f"  Caller caught re-raised: {e}")

# --- CUSTOM EXCEPTIONS ---
# Custom exception classes let callers distinguish between error types
# without parsing string messages.

class AutomationError(Exception):
    """Base exception for all automation framework errors."""
    pass

class ElementNotFoundError(AutomationError):
    """Raised when a UI element cannot be located within the timeout."""
    def __init__(self, selector, timeout):
        self.selector = selector
        self.timeout  = timeout
        super().__init__(f"Element not found: '{selector}' after {timeout}s")

class NavigationError(AutomationError):
    """Raised when the browser fails to reach the expected URL."""
    def __init__(self, url, actual_url=None):
        self.url        = url
        self.actual_url = actual_url
        detail = f" (landed on {actual_url!r})" if actual_url else ""
        super().__init__(f"Navigation failed to '{url}'{detail}")

class ApiAssertionError(AutomationError):
    """Raised when an API response does not match expectations."""
    def __init__(self, message, expected=None, actual=None):
        self.expected = expected
        self.actual   = actual
        super().__init__(message)

# Raise and catch a custom exception
try:
    raise ElementNotFoundError("#submit-btn", timeout=10)
except ElementNotFoundError as e:
    print(f"\n  ElementNotFoundError: {e}")
    print(f"  selector={e.selector}  timeout={e.timeout}")

try:
    raise ApiAssertionError("Status mismatch", expected=200, actual=404)
except ApiAssertionError as e:
    print(f"  ApiAssertionError: {e}  (expected={e.expected}, actual={e.actual})")

# --- PRACTICAL EXAMPLE: run_step() Wrapper ---
# A wrapper that catches any exception from a test step, records the result,
# and lets the suite continue rather than crashing on the first failure.

print("\n--- run_step() Demo ---")

def run_step(step_name, fn, *args, **kwargs):
    """
    Execute fn(*args, **kwargs) as a named test step.
    Returns (passed: bool, error: Exception|None).
    Catches all exceptions so the suite can continue.
    """
    try:
        fn(*args, **kwargs)
        print(f"  PASS  {step_name}")
        return True, None
    except AutomationError as e:
        print(f"  FAIL  {step_name}  -  {type(e).__name__}: {e}")
        return False, e
    except Exception as e:
        print(f"  ERROR {step_name}  -  Unexpected {type(e).__name__}: {e}")
        return False, e

# Define some test step functions
def step_navigate():
    navigate_to("https://staging.myapp.com/login")

def step_find_missing():
    raise ElementNotFoundError("#login-form", timeout=5)

def step_assert_title():
    title = "Sign In  -  MyApp"
    if "Welcome" in title:
        raise ApiAssertionError("Wrong page title", expected="Welcome", actual=title)

def step_unexpected_crash():
    raise KeyError("Internal simulation error")

steps = [
    ("Navigate to login page", step_navigate),
    ("Find login form",        step_find_missing),
    ("Assert page title",      step_assert_title),
    ("Unexpected crash",       step_unexpected_crash),
]

results = []
for name, fn in steps:
    passed, err = run_step(name, fn)
    results.append((name, passed))

total  = len(results)
passed = sum(1 for _, p in results if p)
print(f"\n  Summary: {passed}/{total} steps passed")

# EXERCISES:
# 1. Add a TimeoutError(AutomationError) custom exception with attributes
#    `operation` and `timeout_seconds`. Raise it in a simulated wait_for()
#    function that gives up after a configurable number of "ticks".
#
# 2. Modify run_step() to support a `retries` parameter. If the step raises
#    an exception and retries > 0, retry that many times before marking as FAIL.
#    Log each retry attempt with its number.
#
# 3. Write a test_suite_runner(steps) function that uses run_step() internally,
#    stops running steps after the first FAIL if stop_on_failure=True is passed,
#    and returns a dict {"passed": n, "failed": n, "errors": [list of step names]}.
