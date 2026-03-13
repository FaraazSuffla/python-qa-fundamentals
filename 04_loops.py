# LESSON 04: Loops
#
# Loops are the engine behind data-driven testing. Instead of writing one test
# per input, you write one test and loop over a table of inputs. The same
# pattern drives cross-browser runs, environment matrices, retry logic, and
# polling for an element to appear.
#
# In QA automation, loops let you:
#   - Run the same scenario with dozens of credential pairs
#   - Execute every test across Chrome/Firefox/Safari in one pass
#   - Poll until a condition is true (with a timeout to avoid infinite waits)
#   - Enumerate results to know which iteration number produced a failure
#
# This lesson covers: for, range, enumerate, while, break, continue,
# nested loops, and practical data-driven test execution.

# --- FOR LOOP ---

browsers = ["chromium", "firefox", "webkit"]

for browser in browsers:
    print(f"Running tests on: {browser}")

# --- RANGE ---

print("\nRetry sequence:")
for attempt in range(1, 4):   # 1, 2, 3
    print(f"  Attempt {attempt}/3")

# range(start, stop, step)
for delay in range(0, 6, 2):   # 0, 2, 4
    print(f"  Polling after {delay}s...")

# --- ENUMERATE ---
# enumerate() gives you the index and value together  -  no off-by-one errors

test_names = [
    "test_login_valid",
    "test_login_invalid_password",
    "test_login_empty_fields",
    "test_logout",
]

print("\nTest plan:")
for i, name in enumerate(test_names, start=1):
    print(f"  [{i:02d}] {name}")

# --- WHILE LOOP ---
# Use while for polling  -  waiting until something is true or a timeout fires

print("\nPolling for element:")
max_wait = 5       # seconds
elapsed = 0
poll_interval = 1
element_found = False

while elapsed < max_wait:
    # Simulate finding the element after 3 seconds
    if elapsed >= 3:
        element_found = True
        break
    print(f"  Waiting... {elapsed}s elapsed")
    elapsed += poll_interval

if element_found:
    print(f"  Element appeared at {elapsed}s")
else:
    print(f"  Timeout after {max_wait}s  -  element not found")

# --- BREAK AND CONTINUE ---

print("\nSkipping disabled tests:")
tests = [
    ("test_login_valid", True),
    ("test_login_2fa", False),        # disabled
    ("test_password_reset", True),
    ("test_session_expiry", False),   # disabled
    ("test_logout", True),
]

for name, enabled in tests:
    if not enabled:
        print(f"  SKIP  {name}")
        continue   # jump to next iteration
    print(f"  RUN   {name}")

print("\nStop-on-first-failure mode:")
for name, enabled in tests:
    if not enabled:
        continue
    # Simulate a failure on test_password_reset
    result = "FAIL" if name == "test_password_reset" else "PASS"
    print(f"  {result}  {name}")
    if result == "FAIL":
        print("  Stop-on-failure: aborting run")
        break

# --- NESTED LOOPS ---
# Cross-browser × environment matrix  -  every combination in one structure

print("\nCross-browser / environment matrix:")
environments = ["staging", "prod"]
browsers = ["chromium", "firefox", "webkit"]

total = 0
for env in environments:
    for browser in browsers:
        total += 1
        print(f"  [{total:02d}] env={env:8s}  browser={browser}")

print(f"  Total combinations: {total}")

# --- PRACTICAL EXAMPLE: Data-Driven Login Tests ---
# Run the same login scenario for multiple credential pairs and track results.

print("\n--- Data-Driven Login Tests ---")

login_scenarios = [
    {"username": "admin@example.com",  "password": "correct_pass",  "expected": 200},
    {"username": "user@example.com",   "password": "correct_pass",  "expected": 200},
    {"username": "admin@example.com",  "password": "wrong_pass",    "expected": 401},
    {"username": "unknown@example.com","password": "any_pass",      "expected": 404},
    {"username": "",                   "password": "",               "expected": 400},
]

def simulate_login(username, password):
    """Simulate an API login call. Returns HTTP status code."""
    if not username or not password:
        return 400
    if username == "unknown@example.com":
        return 404
    if password == "wrong_pass":
        return 401
    return 200

passed = 0
failed = 0
failures = []

for i, scenario in enumerate(login_scenarios, start=1):
    actual = simulate_login(scenario["username"], scenario["password"])
    expected = scenario["expected"]
    status = "PASS" if actual == expected else "FAIL"

    print(f"  [{i}] {status} | user={scenario['username'] or '(empty)':<25s} "
          f"expected={expected} actual={actual}")

    if status == "PASS":
        passed += 1
    else:
        failed += 1
        failures.append(f"Scenario {i}: expected {expected}, got {actual}")

print(f"\n  Results: {passed} passed, {failed} failed out of {len(login_scenarios)}")
if failures:
    print("  Failures:")
    for f in failures:
        print(f"    - {f}")

# EXERCISES:
# 1. Write a loop that iterates over a list of API endpoints (at least 5),
#    simulates a GET request returning a status code, and counts how many
#    returned 200, how many returned 404, and how many returned 5xx errors.
#
# 2. Implement a polling function wait_for(condition_fn, timeout=10, interval=1)
#    that calls condition_fn() repeatedly until it returns True or the timeout
#    is exceeded. Use a while loop with a counter (no time.sleep needed here).
#    Hint: condition_fn is a callable that returns bool.
#
# 3. Build a test matrix loop: given a list of 3 roles (admin, editor, viewer)
#    and a list of 4 pages (/dashboard, /reports, /settings, /admin), print
#    which role/page combinations should return 200 and which should return 403.
#    Use a nested loop and a simple access control dict to decide.
