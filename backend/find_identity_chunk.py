import requests, re

# Get runtime to find chunk mappings
r = requests.get('https://cdn.web-global.fds.api.mi-img.com/mcfe--mi-account/static/static/js/runtime-main.2b28bac8.js', timeout=10)
text = r.text

# Find chunk hash map
maps = re.findall(r'\{((?:\d+:\s*"[a-f0-9]+",?\s*)+)\}', text)
chunk_map = {}
for m in maps:
    pairs = re.findall(r'(\d+):\s*"([a-f0-9]+)"', m)
    for cid, chash in pairs:
        chunk_map[cid] = chash

print(f"Found {len(chunk_map)} chunks")
base = "https://cdn.web-global.fds.api.mi-img.com/mcfe--mi-account/static/static/js/"

for cid, chash in sorted(chunk_map.items(), key=lambda x: int(x[0])):
    url = f"{base}{cid}.{chash}.chunk.js"
    try:
        r2 = requests.get(url, timeout=10)
        txt = r2.text
        if "identity" in txt.lower() and ("send" in txt.lower() or "check" in txt.lower()):
            print(f"\nChunk {cid} contains identity code!")
            # Look for API paths
            endpoints = re.findall(r'["\']([^"\']*identity[^"\']*)["\']', txt)
            for ep in sorted(set(endpoints)):
                if "/" in ep:
                    print(f"  path: {ep}")
            # Look for method-like patterns
            methods = re.findall(r'["\']([^"\']*(?:send|check|verify|trust)[^"\']*)["\']', txt, re.IGNORECASE)
            for m in sorted(set(methods)):
                if len(m) < 80:
                    print(f"  method: {m}")
            with open(f"/tmp/xiaomi_chunk_{cid}.js", "w") as f:
                f.write(txt)
            print(f"  Saved to /tmp/xiaomi_chunk_{cid}.js")
    except Exception as e:
        print(f"  chunk {cid}: {e}")
