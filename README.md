# Python QA Fundamentals

A structured curriculum teaching Python fundamentals through a QA automation lens.
Each concept gets its own numbered `.py` file. Every file is self-contained and
runnable with `python <filename>`.

## Getting Started

Requires **Python 3.8+** only — no external packages needed.

```bash
python 01_variables_and_types.py
python 02_strings.py
# ... and so on through 15
```

## Curriculum

| # | File | Concept | QA Use Case |
|---|------|---------|-------------|
| 01 | `01_variables_and_types.py` | Variables & Data Types | Store URLs, timeouts, status codes, test results |
| 02 | `02_strings.py` | Strings | Build URLs, parse log lines, scrub sensitive data |
| 03 | `03_conditionals.py` | Conditionals | Evaluate test results, check status codes |
| 04 | `04_loops.py` | Loops | Data-driven tests, cross-browser/environment matrices |
| 05 | `05_functions.py` | Functions | Reusable test helpers and assertion utilities |
| 06 | `06_lists_and_tuples.py` | Lists & Tuples | Track test results, store immutable config |
| 07 | `07_dictionaries.py` | Dictionaries | API responses, request payloads, test configs |
| 08 | `08_error_handling.py` | Error Handling | Graceful test failures, custom exceptions |
| 09 | `09_file_io.py` | File I/O | Test reports (CSV/JSON), log files, test data |
| 10 | `10_classes_and_oop.py` | Classes & OOP | Page Object Model, test result tracking |
| 11 | `11_modules_and_imports.py` | Modules & Imports | Env vars, timestamps, test ID generation |
| 12 | `12_assertions.py` | Assertions | Fluent Expect API inspired by Playwright |
| 13 | `13_working_with_json.py` | JSON | Parse API responses, read/write test configs |
| 14 | `14_regex.py` | Regular Expressions | Parse logs, validate emails/URLs, scrub secrets |
| 15 | `15_list_comprehensions.py` | List Comprehensions | Filter test results, transform data concisely |

## What to Learn Next

After completing this curriculum, explore these QA automation tools:

| Tool | Purpose |
|------|---------|
| **pytest** | Python's standard test framework — fixtures, parametrize, plugins |
| **Playwright** | Browser automation with a modern async-friendly Python API |
| **requests** | HTTP client for API testing |
| **Allure** | Rich test reporting with steps, attachments, and history |
