# LESSON 12: Assertions
#
# An assertion is a statement that something must be true at a specific point
# in a program. If it is not, execution stops immediately with a clear error.
# Assertions are the core mechanism of automated testing: you assert that the
# app produced the output you expected.
#
# Python's built-in `assert` statement is simple but produces unhelpful default
# messages. The real testing frameworks (pytest, unittest) build richer assertion
# helpers on top of this primitive. You can do the same with a class.
#
# Playwright (the browser automation framework) popularised a fluent assertion
# API: expect(locator).to_be_visible(), expect(response).to_have_status(200).
# The Expect class in this lesson mirrors that style for regular Python values,
# giving you assertion methods that produce precise, readable failure messages.
#
# This lesson covers: assert statement, assertion messages, a custom fluent
# Expect class with multiple assertion methods, and end-to-end examples.

# --- ASSERT STATEMENT ---
# assert <condition>, "message shown if condition is False"

status_code = 200
assert status_code == 200

# With a message  -  always include one so failures are self-explaining
assert status_code < 500, f"Server error: status={status_code}"

response_body = {"token": "abc123", "user_id": 42, "role": "admin"}
assert "token" in response_body, "Response body must contain a 'token' field"
assert isinstance(response_body["user_id"], int), "user_id must be an integer"

# assert raises AssertionError  -  you can catch it in test wrappers
try:
    assert status_code == 404, f"Expected 404, got {status_code}"
except AssertionError as e:
    print(f"Caught AssertionError: {e}")

# CAUTION: Python can strip assertions with the -O (optimise) flag.
# For production validation logic use `if ... raise` instead.
# Assertions are fine inside test code because tests are never run optimised.

# --- ASSERT WITH MULTIPLE CONDITIONS ---

def assert_successful_response(status, body, required_keys=()):
    """Assert that an API response represents a success."""
    assert isinstance(status, int), f"status must be int, got {type(status).__name__}"
    assert 200 <= status < 300, f"Expected 2xx status, got {status}"
    assert body is not None,  "Response body must not be None"
    for key in required_keys:
        assert key in body, f"Response body missing required key: '{key}'"
    print(f"  assert_successful_response: PASS (status={status}, keys={list(required_keys)})")

assert_successful_response(200, response_body, required_keys=("token", "user_id"))
assert_successful_response(201, {"id": 99, "created": True}, required_keys=("id",))

try:
    assert_successful_response(404, {})
except AssertionError as e:
    print(f"  Caught: {e}")

# --- FLUENT EXPECT CLASS ---
# A chainable assertion wrapper inspired by Playwright's expect() API.
# Each method asserts one thing and returns self, enabling chains like:
#   expect(value).not_none().to_equal(200)

class Expect:
    """
    Fluent assertion wrapper.

    Usage:
        expect(response["status"]).to_equal(200)
        expect(body).to_contain_key("token").to_contain_key("user_id")
        expect(title).to_contain("Dashboard")
    """

    def __init__(self, value, label=None):
        """
        Args:
            value:         The actual value to assert against.
            label (str):   Optional human-readable label shown in failure messages.
        """
        self._value = value
        self._label = label or repr(value)

    # --- Core value assertions ---

    def to_equal(self, expected):
        """Assert that the value equals expected."""
        assert self._value == expected, (
            f"Expected {self._label} to equal {expected!r}, "
            f"but got {self._value!r}"
        )
        return self

    def not_to_equal(self, unexpected):
        """Assert that the value does not equal unexpected."""
        assert self._value != unexpected, (
            f"Expected {self._label} not to equal {unexpected!r}"
        )
        return self

    def to_be_truthy(self):
        """Assert that bool(value) is True."""
        assert bool(self._value), (
            f"Expected {self._label} to be truthy, but got {self._value!r}"
        )
        return self

    def to_be_falsy(self):
        """Assert that bool(value) is False."""
        assert not bool(self._value), (
            f"Expected {self._label} to be falsy, but got {self._value!r}"
        )
        return self

    def not_none(self):
        """Assert that the value is not None."""
        assert self._value is not None, (
            f"Expected {self._label} to not be None"
        )
        return self

    def to_be_none(self):
        """Assert that the value is None."""
        assert self._value is None, (
            f"Expected {self._label} to be None, but got {self._value!r}"
        )
        return self

    # --- Type assertions ---

    def to_be_instance_of(self, expected_type):
        """Assert that the value is an instance of expected_type."""
        assert isinstance(self._value, expected_type), (
            f"Expected {self._label} to be {expected_type.__name__}, "
            f"but got {type(self._value).__name__}"
        )
        return self

    # --- HTTP / API assertions ---

    def to_have_status(self, expected_status):
        """Assert an HTTP status code. Alias for to_equal with a clear label."""
        assert self._value == expected_status, (
            f"Expected HTTP status {expected_status}, got {self._value}"
        )
        return self

    def to_be_success_status(self):
        """Assert the value is a 2xx HTTP status code."""
        assert isinstance(self._value, int) and 200 <= self._value < 300, (
            f"Expected a 2xx status code, got {self._value}"
        )
        return self

    # --- String assertions ---

    def to_contain(self, substring):
        """Assert that the string value contains substring."""
        assert substring in str(self._value), (
            f"Expected {self._label} to contain {substring!r}, "
            f"but got {self._value!r}"
        )
        return self

    def not_to_contain(self, substring):
        """Assert that the string value does not contain substring."""
        assert substring not in str(self._value), (
            f"Expected {self._label} not to contain {substring!r}, "
            f"but it did: {self._value!r}"
        )
        return self

    def to_start_with(self, prefix):
        """Assert that the string value starts with prefix."""
        assert str(self._value).startswith(prefix), (
            f"Expected {self._label} to start with {prefix!r}, "
            f"but got {self._value!r}"
        )
        return self

    # --- Dict assertions ---

    def to_contain_key(self, key):
        """Assert that the dict value contains key."""
        assert key in self._value, (
            f"Expected {self._label} to contain key {key!r}, "
            f"but keys are: {list(self._value.keys())}"
        )
        return self

    def not_to_contain_key(self, key):
        """Assert that the dict value does not contain key."""
        assert key not in self._value, (
            f"Expected {self._label} not to contain key {key!r}"
        )
        return self

    # --- Numeric assertions ---

    def to_be_greater_than(self, threshold):
        """Assert value > threshold."""
        assert self._value > threshold, (
            f"Expected {self._label} > {threshold}, got {self._value}"
        )
        return self

    def to_be_less_than(self, threshold):
        """Assert value < threshold."""
        assert self._value < threshold, (
            f"Expected {self._label} < {threshold}, got {self._value}"
        )
        return self

    def to_be_within(self, low, high):
        """Assert low <= value <= high."""
        assert low <= self._value <= high, (
            f"Expected {self._label} to be within [{low}, {high}], got {self._value}"
        )
        return self

    # --- List / collection assertions ---

    def to_have_length(self, expected_length):
        """Assert len(value) == expected_length."""
        actual_len = len(self._value)
        assert actual_len == expected_length, (
            f"Expected {self._label} to have length {expected_length}, "
            f"got {actual_len}"
        )
        return self

    def to_be_empty(self):
        """Assert that the collection is empty."""
        assert len(self._value) == 0, (
            f"Expected {self._label} to be empty, but has {len(self._value)} items"
        )
        return self

    def to_include(self, item):
        """Assert that item is in the collection."""
        assert item in self._value, (
            f"Expected {self._label} to include {item!r}"
        )
        return self


# Convenience function  -  mirrors Playwright's expect() function
def expect(value, label=None):
    """Create an Expect wrapper for value."""
    return Expect(value, label)


# --- USING EXPECT ---

print("--- Basic assertions ---")
expect(200, "status").to_equal(200)
expect("Dashboard  -  MyApp", "page title").to_contain("Dashboard")
expect({"token": "abc", "user_id": 42}).to_contain_key("token").to_contain_key("user_id")
expect(1.42, "response time").to_be_less_than(2.0)
expect([1, 2, 3]).to_have_length(3).to_include(2)
print("  All assertions passed!")

print("\n--- Failure messages ---")

# Show what good failure messages look like
failure_cases = [
    lambda: expect(404, "status").to_have_status(200),
    lambda: expect("Welcome", "page title").to_contain("Dashboard"),
    lambda: expect(3.1,  "response time (s)").to_be_less_than(2.0),
    lambda: expect(None, "user_id").not_none(),
]

for fn in failure_cases:
    try:
        fn()
    except AssertionError as e:
        print(f"  AssertionError: {e}")

# --- PRACTICAL EXAMPLE: Validate a Mock API Response End-to-End ---

print("\n--- End-to-End API Response Validation ---")

mock_response = {
    "status":  200,
    "headers": {"Content-Type": "application/json", "X-Request-Id": "req-001"},
    "body": {
        "token":      "eyJhbGciOiJIUzI1NiJ9.payload.sig",
        "user_id":    42,
        "role":       "admin",
        "expires_in": 3600,
        "verified":   True,
    },
    "elapsed_ms": 145,
}

def validate_login_api_response(response):
    """Use Expect to validate a complete login API response."""
    body = response.get("body", {})

    (expect(response["status"], "HTTP status")
        .to_have_status(200)
        .to_be_success_status())

    (expect(response["headers"], "headers")
        .to_contain_key("Content-Type")
        .to_contain_key("X-Request-Id"))

    (expect(response["headers"]["Content-Type"], "Content-Type")
        .to_contain("application/json"))

    (expect(body, "response body")
        .to_contain_key("token")
        .to_contain_key("user_id")
        .to_contain_key("role")
        .to_contain_key("expires_in"))

    expect(body["token"],      "token").not_none().to_start_with("eyJ")
    expect(body["user_id"],    "user_id").to_be_instance_of(int).to_be_greater_than(0)
    expect(body["role"],       "role").to_equal("admin")
    expect(body["expires_in"], "expires_in").to_be_greater_than(0)
    expect(body["verified"],   "verified").to_be_truthy()

    (expect(response["elapsed_ms"], "elapsed_ms")
        .to_be_greater_than(0)
        .to_be_less_than(2000))

    print("  All response assertions passed!")

validate_login_api_response(mock_response)

# EXERCISES:
# 1. Add an Expect.to_match_regex(pattern) method that asserts re.search(pattern,
#    str(value)) is not None. Test it against a JWT token format pattern.
#    Hint: import re; re.search(r'^eyJ', token) should match a valid JWT.
#
# 2. Add an Expect.to_have_keys(*keys) convenience method that calls
#    to_contain_key() for each key in keys. Use it to shorten the body
#    assertion in validate_login_api_response().
#
# 3. Write an expect_all(items, assertion_fn) helper that calls assertion_fn
#    on each item in items and collects all failures into a list, then raises
#    a single AssertionError listing all failures at once (so you see every
#    issue in one run rather than stopping at the first failure).
