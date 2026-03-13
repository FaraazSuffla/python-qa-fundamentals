# LESSON 03: Conditionals
http_status = 200
if http_status == 200:
    print("Request succeeded")
else:
    print("Request failed")

def interpret_status(code):
    if code == 200: return "OK"
    elif code == 201: return "Created"
    elif code == 204: return "No Content"
    elif code == 400: return "Bad Request"
    elif code == 401: return "Unauthorized"
    elif code == 403: return "Forbidden"
    elif code == 404: return "Not Found"
    elif code == 500: return "Internal Server Error"
    else: return f"Unknown: {code}"

for code in [200, 201, 401, 404, 500]:
    print(f"  {code} -> {interpret_status(code)}")

response_time, sla_limit, warn = 1.85, 2.0, 1.5
if response_time > sla_limit:
    print(f"SLA BREACH: {response_time}s")
elif response_time > warn:
    print(f"WARNING: {response_time}s close to limit")
else:
    print(f"PASS: {response_time}s within SLA")

is_authenticated, has_permission, is_admin = True, False, True
if is_authenticated and has_permission:
    print("Access granted")
else:
    print("Access denied")

if is_authenticated or is_admin:
    print("Can view dashboard")

valid_envs = ["dev", "staging", "prod"]
env = "staging"
if env in valid_envs:
    print(f"{env} is valid")

element = None
if element is None:
    print("Element not found")

def evaluate_test(name, actual, expected, time, max_t):
    if actual == expected and time <= max_t:
        print(f"PASS | {name}")
        return True
    elif actual != expected:
        print(f"FAIL | {name} | expected {expected} got {actual}")
        return False
    else:
        print(f"SLOW | {name} | {time}s > {max_t}s")
        return False

evaluate_test("GET /api/users", 200, 200, 0.45, 2.0)
evaluate_test("POST /api/login", 401, 200, 0.32, 2.0)
evaluate_test("GET /api/products", 200, 200, 2.81, 2.0)

score = 87
grade = "PASS" if score >= 70 else "FAIL"
print(f"Score: {score} -> {grade}")

# EXERCISES:
# 1. Write is_valid_email(email) - returns True if "@" and "." in email
# 2. Write classify_response_time(ms) - Fast/Acceptable/Slow/Critical
# 3. Conditional checking status==200, body not None, "error" not in body
