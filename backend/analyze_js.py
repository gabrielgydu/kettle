import requests, re

r = requests.get('https://cdn.web-global.fds.api.mi-img.com/mcfe--mi-account/static/static/js/main.6fd10b10.js', timeout=10)
text = r.text

# Search for all URL-like patterns with identity
patterns = [
    r'["\']([^"\']*(?:identity|verify|sendCode|checkCode|getSms|trustDevice)[^"\']*)["\']',
    r'((?:/fe)?/service/[^"\';\s]+)',
    r'((?:https?://)?[^"\';\s]*(?:identity|verify)[^"\';\s]*)',
]

found = set()
for p in patterns:
    for m in re.findall(p, text, re.IGNORECASE):
        if len(m) > 5 and len(m) < 200:
            found.add(m)

print("=== URL patterns ===")
for f in sorted(found):
    print(f"  {f}")

# Search for API method definitions
print("\n=== API methods around identity ===")
for match in re.finditer(r'.{0,300}(?:sendSms|checkCode|verifyCode|trustDevice|authCheck).{0,300}', text, re.IGNORECASE):
    s = match.group()
    # Clean up
    print(s[:400])
    print("---")

# Look for fetch/axios calls near identity
print("\n=== Fetch/post near identity ===")
for match in re.finditer(r'(?:\.post|\.get|fetch)\s*\([^)]*identity[^)]*\)', text, re.IGNORECASE):
    print(match.group()[:200])
