# LESSON 06: Lists and Tuples
#
# Lists and tuples are Python's ordered sequence types. The key difference:
# lists are mutable (you can add, remove, and reorder items) while tuples are
# immutable (fixed at creation time). This distinction maps naturally onto QA:
# a list of test results grows as tests run; a tuple of browser + version is
# a fixed configuration that should never change mid-run.
#
# In QA automation you use lists to accumulate test results, build ordered
# collections of test steps, and filter/sort large datasets. You use tuples
# for things that should be read-only: browser configs, environment pairs,
# coordinate values, or function return values with multiple parts.
#
# This lesson covers: list creation/indexing/slicing, append/insert/remove/pop,
# sorting, filtering, tuples as immutable config, and a TestSuite class.

# --- LIST CREATION AND INDEXING ---

browsers = ["chromium", "firefox", "webkit"]
endpoints = ["/login", "/dashboard", "/profile", "/settings", "/logout"]

print(browsers[0])    # chromium  (first)
print(browsers[-1])   # webkit    (last)
print(endpoints[1])   # /dashboard

# --- SLICING ---
# list[start:stop:step]  -  stop is exclusive

print(endpoints[1:4])    # ['/dashboard', '/profile', '/settings']
print(endpoints[:2])     # ['/login', '/dashboard']
print(endpoints[3:])     # ['/settings', '/logout']
print(browsers[::-1])    # reversed: ['webkit', 'firefox', 'chromium']

# --- MODIFYING LISTS ---

results = []

# append adds to the end (most common  -  O(1))
results.append({"test": "test_login_valid", "status": "PASS"})
results.append({"test": "test_login_invalid", "status": "PASS"})
results.append({"test": "test_logout", "status": "FAIL"})
print(f"After append: {len(results)} results")

# insert at a specific position (prepend to run first)
results.insert(0, {"test": "test_homepage_loads", "status": "PASS"})
print(f"First result: {results[0]['test']}")

# pop removes and returns by index (default: last item)
last = results.pop()
print(f"Removed: {last['test']}")

# remove deletes by value  -  raises ValueError if not found
browsers_copy = browsers.copy()
browsers_copy.remove("firefox")
print(f"After remove: {browsers_copy}")

# --- SORTING ---

response_times = [1.23, 0.45, 2.81, 0.98, 1.67, 0.32]

# sorted() returns a new list; .sort() modifies in place
ascending = sorted(response_times)
descending = sorted(response_times, reverse=True)
print(f"Fastest: {ascending[0]}s   Slowest: {ascending[-1]}s")

# Sort test results by test name
test_results = [
    {"name": "test_logout", "duration": 0.8, "status": "PASS"},
    {"name": "test_login_valid", "duration": 1.2, "status": "PASS"},
    {"name": "test_login_invalid", "duration": 0.5, "status": "FAIL"},
]
by_name = sorted(test_results, key=lambda r: r["name"])
by_duration = sorted(test_results, key=lambda r: r["duration"], reverse=True)
print(f"Sorted by name: {[r['name'] for r in by_name]}")
print(f"Slowest first: {[r['name'] for r in by_duration]}")

# --- FILTERING ---

# List comprehension (covered fully in lesson 15  -  previewed here)
all_statuses = [200, 404, 200, 500, 201, 404, 200, 503]
failures = [s for s in all_statuses if s >= 400]
successes = [s for s in all_statuses if s < 400]
print(f"Failures: {failures}")
print(f"Successes: {successes}")

failed_tests = [r for r in test_results if r["status"] == "FAIL"]
print(f"Failed tests: {[r['name'] for r in failed_tests]}")

# filter() with a function  -  equivalent but less idiomatic for simple cases
slow_times = list(filter(lambda t: t > 1.0, response_times))
print(f"Slow responses (>1s): {slow_times}")

# --- USEFUL LIST METHODS ---

endpoints_copy = endpoints.copy()
print(len(endpoints_copy))                # 5
print("/login" in endpoints_copy)         # True
print(endpoints_copy.index("/profile"))   # 2
endpoints_copy.reverse()
print(endpoints_copy)

# extend  -  add all items from another list
smoke_tests = ["test_homepage_loads", "test_login_valid"]
regression_tests = ["test_search", "test_checkout", "test_profile_update"]
full_suite = smoke_tests.copy()
full_suite.extend(regression_tests)
print(f"Full suite: {len(full_suite)} tests")

# --- TUPLES AS IMMUTABLE CONFIG ---
# Use tuples when the data should never change after creation.

# Browser configuration (browser_name, version, platform)  -  read-only
chrome_config  = ("chromium", "120.0", "linux")
firefox_config = ("firefox",  "121.0", "linux")
safari_config  = ("webkit",   "17.2",  "macos")

browser_matrix = [chrome_config, firefox_config, safari_config]

for name, version, platform in browser_matrix:   # tuple unpacking
    print(f"  {name:10s} {version:8s} {platform}")

# Trying to modify a tuple raises TypeError
try:
    chrome_config[0] = "chrome"
except TypeError as e:
    print(f"  Tuple is immutable: {e}")

# Tuples as function return values  -  return multiple values cleanly
def get_viewport():
    """Return (width, height) for the current browser viewport."""
    return (1280, 720)

width, height = get_viewport()   # unpack immediately
print(f"Viewport: {width}×{height}")

# Named tuple-like pattern with plain tuples
def make_test_result(name, status, duration):
    return (name, status, duration)

result = make_test_result("test_login_valid", "PASS", 1.23)
name, status, duration = result
print(f"{name}: {status} in {duration}s")

# --- PRACTICAL EXAMPLE: TestSuite class ---

print("\n--- TestSuite ---")

class TestSuite:
    """Manages a collection of test cases and their results."""

    def __init__(self, name):
        self.name = name
        self._test_names = []      # ordered list of registered test names
        self._results = []         # list of (name, status, duration) tuples

    def add_test(self, test_name):
        """Register a test name in the suite."""
        self._test_names.append(test_name)

    def record_result(self, test_name, status, duration):
        """Record the outcome of a test run."""
        self._results.append((test_name, status, duration))

    def get_failures(self):
        """Return a list of (name, duration) for all failed tests."""
        return [(n, d) for n, s, d in self._results if s == "FAIL"]

    def summary(self):
        """Print a pass/fail summary sorted by duration (slowest first)."""
        total   = len(self._results)
        passed  = sum(1 for _, s, _ in self._results if s == "PASS")
        failed  = total - passed
        by_time = sorted(self._results, key=lambda r: r[2], reverse=True)

        print(f"\nSuite: {self.name}")
        print(f"  Total: {total}  Passed: {passed}  Failed: {failed}")
        print("  Results (slowest first):")
        for name, status, duration in by_time:
            marker = "PASS" if status == "PASS" else "FAIL"
            print(f"    {marker} {name:<35s} {duration:.2f}s")

suite = TestSuite("Smoke Tests")
suite.add_test("test_homepage_loads")
suite.add_test("test_login_valid")
suite.add_test("test_login_invalid")
suite.add_test("test_logout")

suite.record_result("test_homepage_loads",  "PASS", 0.34)
suite.record_result("test_login_valid",     "PASS", 1.20)
suite.record_result("test_login_invalid",   "FAIL", 0.55)
suite.record_result("test_logout",          "PASS", 0.81)

suite.summary()
print(f"\n  Failures: {suite.get_failures()}")

# EXERCISES:
# 1. Given a list of response times [0.3, 1.5, 0.8, 2.2, 0.1, 3.1, 0.9],
#    write code to find the median without importing any library (sort + index).
#    Then filter out any times above 2.0s as "outliers" and compute the average
#    of the remaining values.
#
# 2. Extend TestSuite with a method slowest_tests(n=3) that returns the n
#    slowest tests as a list of (name, duration) tuples.
#
# 3. Create a browser_matrix as a list of named tuples or plain tuples
#    (name, version, platform). Write a function that accepts the matrix and
#    returns only the configs for a specific platform (e.g., "linux").
