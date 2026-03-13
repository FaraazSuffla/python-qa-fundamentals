# LESSON 14: Regular Expressions
#
# A regular expression (regex) is a pattern that describes a set of strings.
# Python's `re` module lets you search, match, extract, and replace text using
# these patterns. Regex is most valuable in QA automation when you need to
# extract structured data from unstructured text  -  log files being the primary
# example  -  or when you need to validate that a value conforms to a format
# (valid email, URL, UUID, JWT token) without a schema library.
#
# Key use cases in automation:
#   - Parse log lines to extract timestamps, log levels, and messages
#   - Extract auth tokens or session IDs from log output
#   - Validate that API response fields match expected formats
#   - Scrub passwords, tokens, and API keys from logs before saving
#
# This lesson covers: re.search, re.match, re.fullmatch, re.findall, re.sub,
# re.compile, named groups, and practical log parsing / data scrubbing.

import re

# --- RE.SEARCH ---
# Scan through the string and return the first match, or None.
# This is the most commonly used function.

log_line = "2024-01-15T09:32:11 ERROR LoginPage Element not found: #submit-btn"

match = re.search(r"ERROR", log_line)
if match:
    print(f"Found 'ERROR' at position {match.start()}")

# Groups  -  use parentheses to capture substrings
match = re.search(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})", log_line)
if match:
    print(f"Timestamp: {match.group(1)}")

# --- RE.MATCH ---
# Check only at the beginning of the string (anchored to start).
# Use re.search for "anywhere in string", re.match for "starts with".

url = "https://staging.myapp.com/api/v2/users"
if re.match(r"https?://", url):
    print(f"URL uses HTTP/HTTPS: {url}")

non_url = "ftp://files.example.com"
print(f"ftp:// matches HTTP pattern: {bool(re.match(r'https?://', non_url))}")

# --- RE.FULLMATCH ---
# The entire string must match the pattern.
# Ideal for format validation (email, UUID, version strings).

def is_valid_email(email):
    """Return True if email matches a basic valid email pattern."""
    pattern = r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
    return bool(re.fullmatch(pattern, email))

emails = [
    "admin@example.com",
    "user.name+tag@company.co.uk",
    "invalid-email",
    "@nodomain.com",
    "no-at-sign.com",
    "user@.com",
]
for email in emails:
    status = "valid" if is_valid_email(email) else "INVALID"
    print(f"  {status:<8s} {email}")

# --- RE.FINDALL ---
# Return a list of all non-overlapping matches in the string.
# If the pattern has one group, returns a list of that group's values.
# If the pattern has multiple groups, returns a list of tuples.

response_body = """
{
  "users": [
    {"id": 1, "email": "alice@example.com", "role": "admin"},
    {"id": 2, "email": "bob@company.org",   "role": "editor"},
    {"id": 3, "email": "charlie@test.net",  "role": "viewer"}
  ]
}
"""

# Extract all email addresses from the response body
found_emails = re.findall(r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}', response_body)
print(f"\nEmails found: {found_emails}")

# Extract all user IDs
user_ids = re.findall(r'"id":\s*(\d+)', response_body)
print(f"User IDs: {user_ids}")   # list of strings  -  convert with int() if needed

# Multiple groups → list of tuples
log_block = """
2024-01-15T09:30:01 INFO  LoginPage Navigating to /login
2024-01-15T09:30:02 ERROR LoginPage Element not found: #submit-btn
2024-01-15T09:30:03 WARN  TestRunner Retry 1/3
2024-01-15T09:30:04 INFO  TestRunner Suite complete
"""

pattern = r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})\s+(INFO|ERROR|WARN)\s+(\w+)\s+(.+)'
entries = re.findall(pattern, log_block.strip())
for timestamp, level, component, message in entries:
    print(f"  [{level:5s}] {timestamp}  -  {component}: {message}")

# --- RE.SUB ---
# Replace all matches with a substitution string (or the result of a function).

# Scrub sensitive values from a log line before writing to file
raw_log = "POST /api/login username=alice password=hunter2 token=abc123secret"

# Replace password value
clean = re.sub(r'password=\S+', 'password=***', raw_log)
print(f"\nScrubbed: {clean}")

# Replace multiple patterns at once by chaining or using alternation
def scrub_log_line(line):
    """Remove sensitive values from a log line."""
    patterns = [
        (r'password=\S+',       'password=***'),
        (r'token=\S+',          'token=***'),
        (r'secret=\S+',         'secret=***'),
        (r'Authorization:\s*\S+', 'Authorization: ***'),
        # Mask what looks like a JWT (three base64 segments separated by dots)
        (r'eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+', '[JWT_REDACTED]'),
    ]
    result = line
    for pat, replacement in patterns:
        result = re.sub(pat, replacement, result)
    return result

test_lines = [
    "POST /api/login password=hunter2 token=abc123",
    "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.payload.sig",
    "GET /api/users secret=my_api_key",
    "INFO: User logged in successfully",   # no sensitive data
]

print("\nScrubbed log lines:")
for line in test_lines:
    print(f"  {scrub_log_line(line)}")

# --- RE.COMPILE ---
# Pre-compile a pattern when you'll use it many times in a loop.
# Compiled patterns have the same methods as re (search, findall, sub, etc.)

URL_PATTERN   = re.compile(r'https?://[^\s"\']+')
EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}')
UUID_PATTERN  = re.compile(
    r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', re.IGNORECASE
)

test_strings = [
    "Navigate to https://staging.myapp.com/login",
    "User: admin@example.com, id: 3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "No interesting data here",
]

print("\nPattern matching results:")
for s in test_strings:
    urls   = URL_PATTERN.findall(s)
    emails = EMAIL_PATTERN.findall(s)
    uuids  = UUID_PATTERN.findall(s)
    if urls or emails or uuids:
        print(f"  Input:  {s[:55]}...")
        if urls:   print(f"    URLs:   {urls}")
        if emails: print(f"    Emails: {emails}")
        if uuids:  print(f"    UUIDs:  {uuids}")

# --- NAMED GROUPS ---
# (?P<name>pattern)  -  access captured substrings by name instead of index.

LOG_LINE_PATTERN = re.compile(
    r'(?P<timestamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})'
    r'\s+(?P<level>INFO|ERROR|WARN|DEBUG)'
    r'\s+(?P<component>\w+)'
    r'\s+(?P<message>.+)'
)

def parse_log_line(line):
    """Parse a structured log line using named groups. Returns dict or None."""
    match = LOG_LINE_PATTERN.search(line)
    if not match:
        return None
    return match.groupdict()   # {"timestamp": ..., "level": ..., ...}

sample_lines = [
    "2024-01-15T09:30:01 INFO  LoginPage Navigating to /login",
    "2024-01-15T09:30:02 ERROR LoginPage Element not found: #submit-btn",
    "2024-01-15T09:30:03 WARN  TestRunner Retry 1/3 for test_login_invalid",
    "not a log line  -  will return None",
]

print("\nParsed log lines:")
for line in sample_lines:
    entry = parse_log_line(line)
    if entry:
        print(f"  [{entry['level']:5s}] {entry['timestamp']} "
              f"({entry['component']}): {entry['message']}")
    else:
        print(f"  [SKIP] Could not parse: {line!r}")

# --- PRACTICAL EXAMPLE: Log Parser ---

print("\n--- Log Parser ---")

MULTI_LINE_LOG = """
2024-01-15T09:30:00 INFO  TestRunner Starting suite: Login Tests (5 tests)
2024-01-15T09:30:01 INFO  LoginPage  Navigating to https://staging.myapp.com/login
2024-01-15T09:30:02 INFO  LoginPage  Filling username: admin@example.com
2024-01-15T09:30:02 INFO  LoginPage  Filling password: *** (redacted)
2024-01-15T09:30:03 ERROR LoginPage  POST /api/login status=401 (expected 200)
2024-01-15T09:30:03 WARN  TestRunner Retry 1/3 token=abc123dead
2024-01-15T09:30:04 INFO  LoginPage  POST /api/login status=200
2024-01-15T09:30:05 INFO  Dashboard  Navigated to /dashboard
2024-01-15T09:30:06 WARN  TestRunner Test slow: 2.81s > 2.0s SLA
2024-01-15T09:30:07 INFO  TestRunner Suite complete: 4 passed, 1 failed
"""

def parse_log(log_text):
    """
    Parse a multi-line log into a list of structured entry dicts.
    Scrubs any sensitive values before returning.
    """
    entries = []
    for line in log_text.strip().splitlines():
        line = scrub_log_line(line.strip())
        entry = parse_log_line(line)
        if entry:
            entries.append(entry)
    return entries

def summarise_log(entries):
    """Print a summary: counts by level, list of errors and warnings."""
    from collections import Counter
    counts = Counter(e["level"] for e in entries)
    print(f"  Total entries: {len(entries)}")
    for level, count in sorted(counts.items()):
        print(f"    {level}: {count}")
    errors = [e for e in entries if e["level"] == "ERROR"]
    if errors:
        print(f"  Errors ({len(errors)}):")
        for e in errors:
            print(f"    {e['timestamp']} ({e['component']}): {e['message']}")

entries = parse_log(MULTI_LINE_LOG)
summarise_log(entries)

# EXERCISES:
# 1. Write is_valid_url(url) using re.fullmatch() that accepts http:// and https://
#    URLs, allows port numbers (http://localhost:8080), and rejects bare domains
#    without a scheme. Test against at least 6 examples.
#
# 2. Write extract_test_ids(log_text) that uses re.findall() to extract all
#    test run IDs matching the pattern "run-YYYYMMDD-HHMMSS" from a log string.
#    Hint: r'run-\d{8}-\d{6}'
#
# 3. Write scrub_json_string(json_text) that uses re.sub() to replace the values
#    of any JSON key named "password", "token", "secret", or "api_key" with "***".
#    Pattern: r'"(password|token|secret|api_key)":\s*"[^"]+"'
#    Hint: use a replacement function or a backreference.
