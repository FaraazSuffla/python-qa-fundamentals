# LESSON 02: Strings
#
# Strings are everywhere in QA automation: URLs, selector locators, log lines,
# API response bodies, error messages, test IDs, and report entries are all
# strings at some layer. Being fluent with Python's string methods lets you
# build URLs dynamically, parse structured output without a regex, scrub
# sensitive data before logging, and produce clean, readable test reports.
#
# This lesson covers: f-strings, multiline strings, strip/split/replace,
# startswith/endswith, in/find/count, upper/lower/title, join, and practical
# patterns for URL construction, log parsing, and data scrubbing.

# --- F-STRINGS ---
# f-strings (Python 3.6+) are the preferred way to embed variables in strings.

base_url = "https://staging.myapp.com"
endpoint = "/api/users"
user_id = 42

url = f"{base_url}{endpoint}/{user_id}"
print(url)   # https://staging.myapp.com/api/users/42

status = 200
elapsed = 1.347
print(f"Status: {status} | Elapsed: {elapsed:.2f}s")   # 2 decimal places

test_name = "  login_with_valid_credentials  "
print(f"Running: [{test_name.strip()}]")

# Multiline strings  -  useful for expected response bodies in assertions
expected_body = """
{
  "status": "success",
  "user_id": 42
}
"""
print(expected_body.strip())

# --- CASE METHODS ---

browser_input = "  CHROMIUM  "
browser = browser_input.strip().lower()   # normalize user input
print(browser)   # chromium

env_input = "staging"
print(env_input.upper())    # STAGING
print(env_input.title())    # Staging

# --- STARTSWITH AND ENDSWITH ---

url1 = "https://api.example.com/v2/users"
url2 = "http://localhost:8080/health"

print(url1.startswith("https://"))    # True   -  secure endpoint
print(url2.startswith("https://"))    # False  -  local/insecure
print(url1.endswith("/users"))        # True
print(url1.endswith(".json"))         # False

def is_secure_url(url):
    return url.startswith("https://")

print(is_secure_url(url1))   # True
print(is_secure_url(url2))   # False

# --- IN, FIND, COUNT ---

response_body = '{"status": "error", "message": "Invalid credentials"}'

print("error" in response_body)          # True
print("success" in response_body)        # False
print("error" not in response_body)      # False

idx = response_body.find("message")
print(idx)                               # position of "message" key, or -1 if absent

log_line = "2024-01-15 ERROR ERROR retry limit reached ERROR"
print(log_line.count("ERROR"))           # 3

# --- REPLACE ---

# Scrub a secret token before writing to a log file
raw_log = "POST /api/login token=abc123secret payload={user: admin}"
clean_log = raw_log.replace("abc123secret", "***REDACTED***")
print(clean_log)

# Normalize path separators when building cross-platform paths
windows_path = "results\\reports\\run_001"
unix_path = windows_path.replace("\\", "/")
print(unix_path)   # results/reports/run_001

# --- SPLIT AND JOIN ---

# Parse a log line into its components
log = "2024-01-15T09:32:11 | ERROR | LoginPage | Element not found: #submit-btn"
parts = log.split(" | ")
timestamp   = parts[0]
level       = parts[1]
page        = parts[2]
message     = parts[3]
print(f"Time={timestamp}  Level={level}  Page={page}")
print(f"Message: {message}")

# Build a URL query string from a list of parameters
params = ["page=1", "limit=50", "sort=created_at", "order=desc"]
query_string = "&".join(params)
full_url = f"{base_url}/api/results?{query_string}"
print(full_url)

# Reconstruct a sentence after splitting  -  common when filtering log tokens
words = log.split()
filtered = [w for w in words if w != "|"]
print(" ".join(filtered))

# --- STRIP VARIANTS ---

csv_value = "  passed  \n"
print(repr(csv_value.strip()))    # 'passed'
print(repr(csv_value.lstrip()))   # 'passed  \n'
print(repr(csv_value.rstrip()))   # '  passed'

# --- PRACTICAL EXAMPLE: URL Builder and Log Parser ---

print("\n--- URL Builder ---")

def build_url(base, endpoint, **params):
    """Build a URL with optional query parameters."""
    url = f"{base.rstrip('/')}/{endpoint.lstrip('/')}"
    if params:
        query = "&".join(f"{k}={v}" for k, v in params.items())
        url = f"{url}?{query}"
    return url

print(build_url("https://api.example.com", "/v2/users"))
print(build_url("https://api.example.com", "v2/products", page=2, limit=20))
print(build_url("https://staging.myapp.com/", "/health"))

print("\n--- Log Line Parser ---")

def parse_log_line(line):
    """Parse a structured log line into a dict. Returns None on bad format."""
    parts = line.split(" | ")
    if len(parts) < 4:
        return None
    return {
        "timestamp": parts[0].strip(),
        "level":     parts[1].strip(),
        "component": parts[2].strip(),
        "message":   parts[3].strip(),
    }

def scrub_sensitive(text, patterns=("password=", "token=", "secret=")):
    """Replace sensitive values in a log string before storing."""
    result = text
    for pattern in patterns:
        start = result.find(pattern)
        while start != -1:
            end = result.find(" ", start)
            value_end = end if end != -1 else len(result)
            result = result[:start + len(pattern)] + "***" + result[value_end:]
            start = result.find(pattern, start + len(pattern) + 3)
    return result

sample_logs = [
    "2024-01-15T09:30:00 | INFO  | TestRunner | Starting suite: Login Tests",
    "2024-01-15T09:30:01 | INFO  | LoginPage  | Navigating to /login",
    "2024-01-15T09:30:02 | ERROR | LoginPage  | POST /api/login password=hunter2 failed",
    "2024-01-15T09:30:03 | WARN  | TestRunner | Retry 1/3 for test_login_invalid",
]

for raw_line in sample_logs:
    clean_line = scrub_sensitive(raw_line)
    entry = parse_log_line(clean_line)
    if entry:
        print(f"[{entry['level']}] {entry['timestamp']}  -  {entry['message']}")

# EXERCISES:
# 1. Write normalize_test_id(name) that converts a test display name like
#    "Login With Valid Credentials" into a file-safe ID "login_with_valid_credentials".
#    Hint: use .lower() and .replace(" ", "_")
#
# 2. Write build_locator(strategy, value) that returns a CSS or XPath string
#    like "css=#login-btn" or "xpath=//button[@type='submit']".
#    Validate that strategy is one of ("css", "xpath", "id", "text").
#
# 3. A response header string arrives as "Content-Type: application/json; charset=utf-8".
#    Extract just the MIME type "application/json" using split() and strip().
#    Handle both cases: with and without the charset segment.
