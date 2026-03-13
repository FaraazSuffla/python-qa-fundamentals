# LESSON 01: Variables and Data Types
#
# Python is dynamically typed  -  a variable is a name that points to an object.
# The object itself has a type; the variable does not. This means you can
# reassign a variable to a completely different type, which is flexible but
# requires care in test code.
#
# In QA automation, variables hold the building blocks of every test: the URL
# you are hitting, the timeout you are waiting for, the status code you are
# asserting against. Knowing how to inspect, convert, and validate types lets
# you write helpers that fail loudly on bad input instead of silently producing
# wrong results.
#
# This lesson covers: str, int, float, bool, None, type(), isinstance(),
# and safe type conversion.

# --- STRINGS ---

base_url = "https://api.example.com"
browser = "chromium"
test_name = "Login with valid credentials"
environment = "staging"

print(base_url)
print(type(base_url))   # <class 'str'>

# --- INTEGERS ---

http_status = 200
timeout_seconds = 30
retry_count = 3
port = 8080

print(http_status)
print(type(timeout_seconds))   # <class 'int'>

# --- FLOATS ---

response_time = 1.42
sla_limit = 2.0
wait_interval = 0.5

print(response_time)
print(type(response_time))   # <class 'float'>

# --- BOOLEANS ---

is_headless = True
is_authenticated = False
test_passed = True

print(is_headless)
print(type(is_headless))   # <class 'bool'>

# --- NONE ---
# None represents "no value"  -  common for elements not yet found, optional
# config not set, or an API field absent from the response.

selected_element = None
proxy_url = None

print(selected_element)
print(selected_element is None)   # True  -  always use `is None`, never `== None`

# --- TYPE INSPECTION ---

print(type(base_url))           # <class 'str'>
print(type(http_status))        # <class 'int'>
print(type(response_time))      # <class 'float'>
print(type(is_headless))        # <class 'bool'>
print(type(selected_element))   # <class 'NoneType'>

# isinstance() is preferred in assertions  -  it handles subclasses correctly
print(isinstance(http_status, int))      # True
print(isinstance(response_time, float))  # True
print(isinstance(base_url, str))         # True

# isinstance() accepts a tuple of types  -  useful when int or float are both valid
print(isinstance(http_status, (int, float)))   # True
print(isinstance(response_time, (int, float))) # True

# --- TYPE CONVERSION ---

# String → int: common when reading status codes from a CSV or env variable
raw_status = "404"
status_code = int(raw_status)
print(status_code + 1)   # 405

# String → float: common for response times parsed from log files
raw_time = "1.87"
response_time_parsed = float(raw_time)
print(response_time_parsed < 2.0)   # True

# Int → string: building log messages and URL paths
page_number = 3
url_path = "/api/items?page=" + str(page_number)
print(url_path)   # /api/items?page=3

# Bool from int: any non-zero integer is truthy
print(bool(1))    # True
print(bool(0))    # False
print(bool(200))  # True

# Bool → int: True == 1, False == 0 (handy for counting pass/fail results)
results = [True, True, False, True, False]
pass_count = sum(results)
print(f"Passed: {pass_count}/{len(results)}")   # Passed: 3/5

# --- PRACTICAL EXAMPLE: Test Configuration Block ---
# A typical automation setup assigns all config values up front with explicit
# types so downstream helpers can rely on them.

print("\n--- Test Configuration ---")
cfg_base_url   = "https://staging.myapp.com"
cfg_timeout    = 30
cfg_wait       = 5.0
cfg_browser    = "chromium"
cfg_headless   = True
cfg_retries    = 3
cfg_env        = "staging"
cfg_proxy      = None

print(f"Target:      {cfg_base_url}")
print(f"Browser:     {cfg_browser} (headless={cfg_headless})")
print(f"Timeout:     {cfg_timeout}s  |  Implicit wait: {cfg_wait}s")
print(f"Retries:     {cfg_retries}")
print(f"Environment: {cfg_env}")
print(f"Proxy:       {cfg_proxy if cfg_proxy is not None else 'none'}")

# Validate config types before the suite starts  -  fail fast on bad config
assert isinstance(cfg_base_url, str) and cfg_base_url.startswith("http"), \
    "base_url must be a valid HTTP/HTTPS URL string"
assert isinstance(cfg_timeout, int) and cfg_timeout > 0, \
    "timeout must be a positive integer (seconds)"
assert isinstance(cfg_headless, bool), \
    "headless must be a boolean"
assert cfg_proxy is None or isinstance(cfg_proxy, str), \
    "proxy must be None or a URL string"
print("Config validation: OK")

# EXERCISES:
# 1. Create variables representing a test result:
#    test_name (str), status_code (int), response_time (float),
#    passed (bool), error_message (str or None).
#    Print each value alongside its type using type().
#
# 2. Write a function validate_timeout(value) that uses isinstance() to check
#    the value is an int or float, raises TypeError with a helpful message if
#    not, and raises ValueError if the value is <= 0.
#    Hint: raise TypeError(f"timeout must be numeric, got {type(value).__name__}")
#
# 3. A CSV row arrives as all strings: ["200", "1.34", "True", "GET /api/users"].
#    Convert each element to its proper type (int, float, bool, str) and confirm
#    each with isinstance(). Print the converted values and their types.
