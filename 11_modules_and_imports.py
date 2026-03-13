# LESSON 11: Modules and Imports
#
# A module is any Python file. When your codebase grows beyond one file, imports
# let you organise code into focused modules and share utilities across tests.
# Python's standard library provides modules for nearly everything automation
# needs: file paths, environment variables, dates, random data, and timing.
#
# In QA automation, stdlib modules are used to:
#   - Read secrets from environment variables instead of hardcoding them
#   - Generate unique test IDs from timestamps so runs do not overwrite each other
#   - Produce random test data (usernames, emails, numbers) for each run
#   - Measure elapsed time to enforce SLA thresholds in tests
#   - Build portable file paths that work on Windows and Linux
#
# This lesson covers: import, from X import Y, aliases, os, sys, datetime,
# timedelta, random, and time  -  all through a QA automation lens.

import os
import sys
import time
import random
from datetime import datetime, timedelta

# --- IMPORT STYLES ---
# 'import module'  -  access everything via module.name (explicit, avoids name clashes)
import os       # os.getcwd(), os.path.join(), os.environ
import random   # random.choice(), random.randint()

# 'from module import name'  -  bring a specific name into scope
from datetime import datetime, timedelta

# 'import module as alias'  -  shorten a long module name
import datetime as dt_module   # used below to show the alias pattern

# Never do: from os import *   -  it pollutes your namespace and hides where names come from

# --- OS MODULE ---

# Current working directory and path manipulation
cwd = os.getcwd()
print(f"Working directory: {cwd}")

# os.path.join builds paths correctly on all platforms (/ on Unix, \\ on Windows)
report_dir = os.path.join(cwd, "reports", "2024-01-15")
log_path   = os.path.join(report_dir, "test_run.log")
print(f"Report dir: {report_dir}")
print(f"Log path:   {log_path}")

# os.path utilities
print(os.path.basename(log_path))    # test_run.log
print(os.path.dirname(log_path))     # everything before the filename
print(os.path.splitext("report.json"))  # ('report', '.json')
print(os.path.exists(log_path))      # False  -  path does not exist yet

# File existence checks for test data
def assert_test_data_file(path):
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Test data file not found: {path}")
    print(f"  Test data found: {path}")

# --- ENVIRONMENT VARIABLES ---
# Secrets (passwords, tokens, API keys) must never be hardcoded in test files.
# Read them from environment variables instead.

# os.environ raises KeyError if the variable is missing
# os.environ.get() returns None (or a default)  -  safer for optional config

base_url    = os.environ.get("BASE_URL",    "https://staging.myapp.com")
api_key     = os.environ.get("API_KEY",     "no-key-set")
db_password = os.environ.get("DB_PASSWORD", "")   # empty string signals "not set"
environment = os.environ.get("TEST_ENV",    "staging")

print(f"\nBase URL:    {base_url}")
print(f"Environment: {environment}")
print(f"API key:     {'set' if api_key != 'no-key-set' else 'NOT SET  -  using placeholder'}")
print(f"DB password: {'set' if db_password else 'NOT SET  -  some tests will be skipped'}")

def require_env(name):
    """Read a required environment variable. Raises RuntimeError if absent."""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(
            f"Required environment variable '{name}' is not set. "
            f"Set it before running the test suite."
        )
    return value

# In a real test run: api_key = require_env("API_KEY")
# Here we just demonstrate the pattern:
try:
    secret = require_env("DEFINITELY_NOT_SET_9999")
except RuntimeError as e:
    print(f"  require_env caught: {e}")

# --- DATETIME ---

now = datetime.now()
print(f"\nNow:         {now}")
print(f"Date only:   {now.date()}")
print(f"Time only:   {now.time()}")
print(f"ISO format:  {now.isoformat()}")
print(f"Custom fmt:  {now.strftime('%Y-%m-%d %H:%M:%S')}")

# Generate a unique run ID from the current timestamp
run_id = f"run-{now.strftime('%Y%m%d-%H%M%S')}"
print(f"Run ID:      {run_id}")

# timedelta  -  arithmetic on dates and times
one_hour_ago  = now - timedelta(hours=1)
tomorrow      = now + timedelta(days=1)
in_30_minutes = now + timedelta(minutes=30)

print(f"1 hour ago:  {one_hour_ago.strftime('%H:%M:%S')}")
print(f"Tomorrow:    {tomorrow.date()}")
print(f"In 30 min:   {in_30_minutes.strftime('%H:%M:%S')}")

# Parse a timestamp string from a log file
log_timestamp = "2024-01-15T09:32:11"
parsed_dt = datetime.fromisoformat(log_timestamp)
age = now - parsed_dt
print(f"Log entry age: {int(age.total_seconds())} seconds")

# Token expiry check  -  common in API tests that use short-lived tokens
def is_token_expired(issued_at_iso, ttl_seconds=3600):
    """Return True if the token issued at `issued_at_iso` has expired."""
    issued = datetime.fromisoformat(issued_at_iso)
    expiry = issued + timedelta(seconds=ttl_seconds)
    return datetime.now() > expiry

issued = "2020-01-01T00:00:00"   # old token
print(f"Old token expired: {is_token_expired(issued)}")   # True

# --- RANDOM ---

random.seed(42)   # seed for reproducible output during development

# random.choice  -  pick one item from a list
browsers   = ["chromium", "firefox", "webkit"]
test_browser = random.choice(browsers)
print(f"\nRandom browser: {test_browser}")

environments = ["staging", "staging-eu", "staging-us"]
test_env = random.choice(environments)
print(f"Random env:     {test_env}")

# random.randint  -  inclusive on both ends
user_id = random.randint(1000, 9999)
print(f"Random user ID: {user_id}")

# random.sample  -  n unique items from a list (no repeats)
all_tests = ["test_login", "test_logout", "test_search", "test_checkout",
             "test_profile", "test_admin", "test_reset_password"]
smoke_subset = random.sample(all_tests, k=3)
print(f"Random smoke subset: {smoke_subset}")

# random.shuffle  -  shuffle a list in-place (for randomised test order)
suite = all_tests.copy()
random.shuffle(suite)
print(f"Shuffled order: {suite}")

# Generate a random test email address
def random_email(domain="testdata.example.com"):
    """Generate a unique email for test user creation."""
    suffix = random.randint(10000, 99999)
    ts     = datetime.now().strftime("%H%M%S")
    return f"testuser_{ts}_{suffix}@{domain}"

print(f"Test email:  {random_email()}")
print(f"Test email:  {random_email()}")   # different each call

# --- TIME ---

# time.time()  -  Unix timestamp (float), useful for measuring elapsed time
start = time.time()
# Simulate some work
total = sum(range(100_000))
elapsed = time.time() - start
print(f"\nComputed sum in {elapsed * 1000:.2f}ms")

# time.perf_counter()  -  higher resolution timer, preferred for benchmarks
t0 = time.perf_counter()
for _ in range(10_000):
    _ = [x * 2 for x in range(100)]
t1 = time.perf_counter()
print(f"List comprehension benchmark: {(t1 - t0) * 1000:.2f}ms")

# time.sleep()  -  pause execution (simulates wait_for_element polling delay)
# Keeping sleep very short here so the lesson runs quickly
print("Simulating 0.05s network delay...")
time.sleep(0.05)
print("Done.")

# --- SYS MODULE ---

print(f"\nPython version: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
print(f"Platform:       {sys.platform}")

# sys.exit()  -  exit with a non-zero code to signal failure to CI pipelines
# sys.exit(1)  # disabled  -  would stop this lesson from running

# sys.argv  -  command-line arguments (e.g. python 11_modules.py staging fast)
print(f"Script name: {sys.argv[0]}")
if len(sys.argv) > 1:
    print(f"CLI args: {sys.argv[1:]}")

# --- PRACTICAL EXAMPLE: Test Run Setup Helper ---

print("\n--- Test Run Setup ---")

def setup_test_run(env_prefix=""):
    """
    Build a complete test run configuration from environment variables and
    standard library utilities.

    Returns a dict ready to pass to any test helper.
    """
    now    = datetime.now()
    run_id = f"run-{now.strftime('%Y%m%d-%H%M%S')}-{random.randint(100, 999)}"

    config = {
        "run_id":      run_id,
        "started_at":  now.isoformat(),
        "base_url":    os.environ.get(f"{env_prefix}BASE_URL",    "https://staging.myapp.com"),
        "browser":     os.environ.get(f"{env_prefix}BROWSER",     random.choice(browsers)),
        "environment": os.environ.get(f"{env_prefix}TEST_ENV",    "staging"),
        "timeout":     int(os.environ.get(f"{env_prefix}TIMEOUT", "30")),
        "headless":    os.environ.get(f"{env_prefix}HEADLESS",    "true").lower() == "true",
        "log_path":    os.path.join(os.getcwd(), "logs", f"{run_id}.log"),
        "python":      f"{sys.version_info.major}.{sys.version_info.minor}",
        "platform":    sys.platform,
    }

    print(f"  Run ID:   {config['run_id']}")
    print(f"  URL:      {config['base_url']}")
    print(f"  Browser:  {config['browser']}")
    print(f"  Env:      {config['environment']}")
    print(f"  Headless: {config['headless']}")
    print(f"  Log:      {config['log_path']}")
    return config

cfg = setup_test_run()

# EXERCISES:
# 1. Write generate_test_user() that returns a dict with random but realistic
#    fields: id (randint), email (use random_email()), username (f"user_{id}"),
#    created_at (datetime.now().isoformat()), is_active (True).
#
# 2. Write measure(fn, *args, **kwargs) using time.perf_counter() that runs fn
#    with the given args, prints the elapsed time, and returns the result.
#    Use it to time a list comprehension that squares numbers 1 to 1,000,000.
#
# 3. Write a function get_config() that reads BASE_URL, BROWSER, TEST_ENV, and
#    TIMEOUT from environment variables (with sensible defaults), validates that
#    TIMEOUT can be converted to a positive integer, and raises RuntimeError with
#    a clear message if the conversion fails. Return a typed config dict.
