import re

SECURITY_RULES = [
    {
        "name": "Hardcoded Secret",
        "severity": "Critical",
        "pattern": r"""(?i)(password|api_key|secret|token)\s*=\s*['"][^'"]{4,}['"]""",
        "description": "A password, API key, or secret appears to be hardcoded.",
        "recommendation": "Store sensitive values in environment variables instead of writing them directly in your source code."
    },
    {
        "name": "SQL Injection Risk",
        "severity": "High",
        "pattern": r"""(?i)(execute|executemany)\s*\([^)]*(\+|%|\bf['"])""",
        "description": "SQL query construction may include untrusted input.",
        "recommendation": "Use parameterized SQL queries instead of string concatenation."
    },
    {
        "name": "Unsafe eval()",
        "severity": "High",
        "pattern": r"\beval\s*\(",
        "description": "eval() dynamically executes code and can be dangerous when given untrusted input.",
        "recommendation": "Avoid eval(). Use safer parsing methods such as json.loads() where appropriate."
    },
    {
        "name": "Unsafe exec()",
        "severity": "High",
        "pattern": r"\bexec\s*\(",
        "description": "exec() dynamically executes code and may introduce security risks.",
        "recommendation": "Avoid executing dynamically supplied code."
    },
    {
        "name": "Insecure Subprocess",
        "severity": "High",
        "pattern": r"shell\s*=\s*True",
        "description": "Using shell=True can expose applications to command injection.",
        "recommendation": "Use subprocess with an argument list and shell=False."
    },
    {
        "name": "Unsafe HTML Insertion",
        "severity": "Medium",
        "pattern": r"\.innerHTML\s*=",
        "description": "Inserting untrusted content through innerHTML may cause cross-site scripting (XSS).",
        "recommendation": "Use textContent or sanitize HTML before inserting content."
    },
    {
        "name": "Weak Hash Algorithm",
        "severity": "Medium",
        "pattern": r"(?i)\b(md5|sha1)\s*\(",
        "description": "MD5 and SHA-1 are unsuitable for modern security-sensitive hashing.",
        "recommendation": "Use a modern cryptographic hash or a suitable password-hashing algorithm."
    }
]


def scan_code(code):
    vulnerabilities = []

    for line_number, line in enumerate(code.splitlines(), start=1):
        stripped_line = line.strip()

        if not stripped_line:
            continue

        if stripped_line.startswith(("#", "//")):
            continue

        for rule in SECURITY_RULES:
            if re.search(rule["pattern"], line):
                vulnerabilities.append({
                    "name": rule["name"],
                    "severity": rule["severity"],
                    "line": line_number,
                    "description": rule["description"],
                    "recommendation": rule["recommendation"],
                    "code": stripped_line[:200]
                })

    return vulnerabilities


def get_scan_summary(vulnerabilities):
    summary = {
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0
    }

    for issue in vulnerabilities:
        severity = issue["severity"]

        if severity in summary:
            summary[severity] += 1

    return summary