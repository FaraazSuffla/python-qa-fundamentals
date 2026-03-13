# LESSON 10: Classes and Object-Oriented Programming
#
# Object-Oriented Programming (OOP) lets you bundle data and the functions that
# operate on that data into a single unit called a class. In QA automation, the
# most widely used OOP pattern is the Page Object Model (POM): each page of the
# app under test gets its own class. The class holds that page's locators and
# exposes actions (click_login, fill_username) and queries (get_error_message).
#
# Benefits of POM:
#   - Locators are defined once  -  change one string when the UI changes
#   - Tests read like English: login_page.fill_username("admin").click_submit()
#   - Shared setup/teardown logic lives in a base class, not copied per test
#
# This lesson covers: class, __init__, self, instance methods, __repr__,
# inheritance, super(), a full Page Object Model hierarchy, and a TestRun class.

# --- CLASS BASICS ---

class TestResult:
    """Represents the outcome of a single test case."""

    def __init__(self, name, status, duration, error=None):
        self.name     = name
        self.status   = status      # "PASS" or "FAIL"
        self.duration = duration    # seconds (float)
        self.error    = error       # exception message string or None

    def passed(self):
        """Return True if the test passed."""
        return self.status == "PASS"

    def __repr__(self):
        """Unambiguous string representation  -  shown in debuggers and REPLs."""
        return (f"TestResult(name={self.name!r}, status={self.status!r}, "
                f"duration={self.duration}s)")

    def __str__(self):
        """Readable string representation  -  shown by print()."""
        marker = "PASS" if self.passed() else "FAIL"
        base   = f"{marker} {self.name:<35s} {self.duration:.2f}s"
        return base + (f"  -  {self.error}" if self.error else "")


r1 = TestResult("test_login_valid",   "PASS", 1.23)
r2 = TestResult("test_login_invalid", "FAIL", 0.55, error="Expected 401 got 200")

print(repr(r1))
print(str(r1))
print(str(r2))
print(f"r1 passed: {r1.passed()}")

# --- PAGE OBJECT MODEL ---
# BasePage encapsulates all generic browser interactions.
# Subclasses add page-specific locators and actions.

class BasePage:
    """
    Base class for all page objects.
    Provides common browser interactions and a shared URL-building helper.
    """

    BASE_URL = "https://staging.myapp.com"

    def __init__(self, browser="chromium", timeout=10):
        self.browser  = browser
        self.timeout  = timeout
        self._current_url = None
        print(f"  [{type(self).__name__}] Initialised (browser={browser})")

    def navigate(self, path):
        """Navigate to BASE_URL + path."""
        self._current_url = f"{self.BASE_URL}{path}"
        print(f"  [{type(self).__name__}] Navigating to: {self._current_url}")

    def find_element(self, selector):
        """
        Simulate finding an element.
        Returns a dict if found, raises LookupError if not found.
        """
        # Simulate: selectors starting with '#' are found; others are not
        if selector.startswith("#") or selector.startswith("[data-testid"):
            return {"selector": selector, "visible": True, "text": "element"}
        raise LookupError(f"Element not found: {selector!r} (timeout={self.timeout}s)")

    def click(self, selector):
        """Click an element identified by selector."""
        element = self.find_element(selector)
        print(f"  [{type(self).__name__}] Clicked: {selector}")
        return element

    def fill(self, selector, value):
        """Fill an input element with a value."""
        self.find_element(selector)
        # Mask passwords in log output
        display = "***" if "password" in selector.lower() else repr(value)
        print(f"  [{type(self).__name__}] Filled {selector} = {display}")

    def get_text(self, selector):
        """Return the text content of an element."""
        element = self.find_element(selector)
        return element.get("text", "")

    def current_url(self):
        """Return the current browser URL."""
        return self._current_url

    def __repr__(self):
        return f"{type(self).__name__}(browser={self.browser!r}, url={self._current_url!r})"


class LoginPage(BasePage):
    """Page Object for the /login page."""

    PATH              = "/login"
    SELECTOR_USERNAME = "#username"
    SELECTOR_PASSWORD = "#password"
    SELECTOR_SUBMIT   = "#submit-btn"
    SELECTOR_ERROR    = "[data-testid='error-message']"

    def open(self):
        """Navigate to the login page."""
        self.navigate(self.PATH)
        return self   # fluent  -  lets you chain: LoginPage().open().fill_username(...)

    def fill_username(self, username):
        self.fill(self.SELECTOR_USERNAME, username)
        return self

    def fill_password(self, password):
        self.fill(self.SELECTOR_PASSWORD, password)
        return self

    def click_submit(self):
        self.click(self.SELECTOR_SUBMIT)
        return self

    def get_error_message(self):
        """Return the validation error text, or None if not present."""
        try:
            return self.get_text(self.SELECTOR_ERROR)
        except LookupError:
            return None

    def login(self, username, password):
        """High-level helper: fill credentials and submit in one call."""
        return (self
                .fill_username(username)
                .fill_password(password)
                .click_submit())


class DashboardPage(BasePage):
    """Page Object for the /dashboard page."""

    PATH               = "/dashboard"
    SELECTOR_WELCOME   = "#welcome-message"
    SELECTOR_NAV_ITEMS = "[data-testid='nav-item']"

    def open(self):
        self.navigate(self.PATH)
        return self

    def get_welcome_text(self):
        return self.get_text(self.SELECTOR_WELCOME)

    def get_nav_items(self):
        """Return a list of navigation item labels (simulated)."""
        return ["Home", "Reports", "Settings", "Logout"]


class AdminDashboardPage(DashboardPage):
    """
    Admin variant of the Dashboard  -  inherits all DashboardPage behaviour
    and adds admin-only controls.
    """

    SELECTOR_ADMIN_PANEL  = "#admin-panel"
    SELECTOR_USER_TABLE   = "#user-management-table"

    def __init__(self, browser="chromium", timeout=10):
        super().__init__(browser, timeout)   # call parent __init__
        print(f"  [AdminDashboardPage] Admin controls loaded")

    def open_user_management(self):
        """Open the user management section (admin-only action)."""
        self.click(self.SELECTOR_ADMIN_PANEL)
        print(f"  [AdminDashboardPage] User management panel opened")

    def get_user_count(self):
        """Return the number of users shown in the table (simulated)."""
        return 42


# --- TESTRUN CLASS ---

class TestRun:
    """Accumulates test results and produces a summary report."""

    def __init__(self, suite_name):
        self.suite_name = suite_name
        self._results   = []         # list of TestResult

    def add(self, name, status, duration, error=None):
        """Record a test result."""
        self._results.append(TestResult(name, status, duration, error))

    def passed_count(self):
        return sum(1 for r in self._results if r.passed())

    def failed_count(self):
        return len(self._results) - self.passed_count()

    def failures(self):
        """Return a list of TestResult objects that failed."""
        return [r for r in self._results if not r.passed()]

    def print_summary(self):
        """Print a formatted test run summary."""
        total    = len(self._results)
        passed   = self.passed_count()
        failed   = self.failed_count()
        duration = sum(r.duration for r in self._results)

        print(f"\n{'=' * 50}")
        print(f"Suite: {self.suite_name}")
        print(f"{'=' * 50}")
        for result in self._results:
            print(f"  {result}")
        print(f"{'=' * 50}")
        print(f"Results: {passed}/{total} passed  |  {duration:.2f}s total")
        if failed:
            print(f"Failures ({failed}):")
            for r in self.failures():
                print(f"  - {r.name}: {r.error}")
        print(f"{'=' * 50}")

    def __repr__(self):
        return (f"TestRun(suite={self.suite_name!r}, "
                f"passed={self.passed_count()}, failed={self.failed_count()})")


# --- RUNNING IT ALL TOGETHER ---

print("\n--- Page Object Model Demo ---\n")

# Create page objects
login   = LoginPage(browser="chromium")
dash    = DashboardPage(browser="chromium")
admin   = AdminDashboardPage(browser="firefox", timeout=15)

# Simulate a login flow
login.open()
login.login("admin@example.com", "secretpassword")

# Simulate navigating to dashboard
dash.open()
nav_items = dash.get_nav_items()
print(f"\n  Nav items: {nav_items}")

# Simulate admin actions
admin.open()
admin.open_user_management()
print(f"  User count: {admin.get_user_count()}")

# Record results in a TestRun
run = TestRun("Smoke Tests  -  Login Flow")
run.add("test_login_page_loads",      "PASS", 0.34)
run.add("test_login_valid",           "PASS", 1.20)
run.add("test_login_invalid_pass",    "FAIL", 0.55, error="Expected 401 got 200")
run.add("test_dashboard_nav_visible", "PASS", 0.71)
run.add("test_admin_user_count",      "PASS", 0.88)

run.print_summary()
print(repr(run))

# EXERCISES:
# 1. Add a SettingsPage(BasePage) class with PATH="/settings" and at least three
#    selectors. Implement methods: open(), change_password(old, new), save_changes().
#    Each method should print what it is doing (as the page objects above do).
#
# 2. Add a method TestRun.slowest(n=3) that returns the n slowest TestResult
#    objects sorted by duration descending. Test it on the run above.
#
# 3. Add a class attribute TestRun.PASS_THRESHOLD = 1.0 and a method
#    is_within_sla() that returns True only if every passing test ran in under
#    PASS_THRESHOLD seconds. Print the result after the existing summary.
