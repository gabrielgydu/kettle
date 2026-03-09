import asyncio
import json
import hashlib
import os
import requests
from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv()

EMAIL = os.getenv("XIAOMI_EMAIL", "")
PASSWORD = os.getenv("XIAOMI_PASSWORD", "")


async def main():
    # Step 1: API login
    print("Step 1: API login...")
    session = requests.Session()
    session.headers["User-Agent"] = "APP/com.xiaomi.mihome APPV/9.0.0 iosPassportSDK/4.4.16 iOS/17.0"

    r = session.get("https://account.xiaomi.com/pass/serviceLogin",
                     params={"sid": "xiaomiio", "_json": "true"})
    data = json.loads(r.text.replace("&&&START&&&", ""))

    pwd_hash = hashlib.md5(PASSWORD.encode()).hexdigest().upper()
    r2 = session.post("https://account.xiaomi.com/pass/serviceLoginAuth2", data={
        "sid": "xiaomiio", "_json": "true",
        "qs": data.get("qs"), "callback": data.get("callback"),
        "_sign": data.get("_sign"), "user": EMAIL, "hash": pwd_hash,
    }, allow_redirects=False)
    data2 = json.loads(r2.text.replace("&&&START&&&", ""))
    print(f"  result: {data2.get('result')}")

    if data2.get("location"):
        print("  No verification needed!")
        return await finish_login(session, data2)

    if not data2.get("notificationUrl"):
        print(f"  Unexpected response")
        return

    notify_url = data2["notificationUrl"]
    if notify_url.startswith("/"):
        notify_url = "https://account.xiaomi.com" + notify_url

    # Step 2: Complete verification in Playwright
    print("Step 2: Opening verification page...")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 800})

        # Transfer cookies from requests session
        for cookie in session.cookies:
            await context.add_cookies([{
                "name": cookie.name,
                "value": cookie.value,
                "domain": cookie.domain or ".xiaomi.com",
                "path": cookie.path or "/",
            }])

        page = await context.new_page()
        await page.goto(notify_url)
        await page.wait_for_load_state("networkidle")
        await asyncio.sleep(3)

        # Click Enviar (Send) to send code
        try:
            await page.click('button:has-text("Enviar")')
            print("  Clicked Enviar (send code)")
        except:
            print("  Could not find Enviar button")

        await asyncio.sleep(5)
        await page.screenshot(path="/tmp/xiaomi_code_page.png")

        # Wait for code
        print("  Waiting for code in /tmp/xiaomi_code.txt ...")
        code = None
        for attempt in range(90):
            await asyncio.sleep(2)
            try:
                with open("/tmp/xiaomi_code.txt") as f:
                    code = f.read().strip()
                if code and len(code) == 6 and code.isdigit():
                    print(f"  Got code: {code}")
                    break
                code = None
            except FileNotFoundError:
                pass
            if attempt % 10 == 9:
                print(f"  Still waiting... ({attempt+1})")

        if not code:
            print("  Timed out")
            await browser.close()
            return

        # Enter code
        await page.fill('input:visible', code)
        await asyncio.sleep(1)
        await page.screenshot(path="/tmp/xiaomi_code_entered.png")

        # Click submit
        enviar_buttons = await page.locator('button:has-text("Enviar")').all()
        print(f"  Found {len(enviar_buttons)} Enviar buttons")
        await enviar_buttons[-1].click()
        print("  Clicked submit")

        # Wait for page change
        await asyncio.sleep(8)
        await page.wait_for_load_state("networkidle")
        new_url = page.url
        print(f"  After verify URL: {new_url[:100]}")
        await page.screenshot(path="/tmp/xiaomi_after_verify.png")

        # Capture cookies from the redirect - we should now have a serviceToken
        cookies = await context.cookies()
        service_token = None
        user_id = None
        print("  Cookies after verification:")
        for c in cookies:
            print(f"    {c['name']} = {c['value']} (domain={c['domain']})")
            if c["name"] == "serviceToken":
                service_token = c["value"]
            if c["name"] == "userId":
                user_id = c["value"]

        if service_token and user_id:
            print(f"\n{'='*50}")
            print(f"userId: {user_id}")
            print(f"serviceToken: {service_token}")
            print(f"{'='*50}\n")
            # Fetch devices using these cookies
            s = requests.Session()
            for server in ["us", "de", "sg", "i2", "cn"]:
                url = f"https://{server}.api.io.mi.com/app/home/device_list" if server != "cn" else "https://api.io.mi.com/app/home/device_list"
                try:
                    r = s.post(url,
                        data={"data": json.dumps({"getVirtualModel": False, "getHuamiDevices": 0})},
                        cookies={"userId": user_id, "serviceToken": service_token},
                        headers={"x-xiaomi-protocal-flag-cli": "PROTOCAL-HTTP2"},
                        timeout=10)
                    devs = r.json()
                    if devs.get("result") and devs["result"].get("list"):
                        print(f"\n=== Devices in {server} ===")
                        for d in devs["result"]["list"]:
                            print(f"  name: {d.get('name')}")
                            print(f"  model: {d.get('model')}")
                            print(f"  ip: {d.get('localip')}")
                            print(f"  token: {d.get('token')}")
                            print(f"  did: {d.get('did')}")
                            print()
                    else:
                        print(f"{server}: {devs.get('message', 'no devices')}")
                except Exception as e:
                    print(f"{server}: {e}")
            await browser.close()
            return

        # No token from browser, try API login as fallback
        await browser.close()

    # Step 3: Retry API login
    print("Step 3: Retrying API login...")
    for attempt in range(3):
        s = requests.Session()
        s.headers["User-Agent"] = "APP/com.xiaomi.mihome APPV/9.0.0 iosPassportSDK/4.4.16 iOS/17.0"

        r = s.get("https://account.xiaomi.com/pass/serviceLogin",
                   params={"sid": "xiaomiio", "_json": "true"})
        d = json.loads(r.text.replace("&&&START&&&", ""))

        r2 = s.post("https://account.xiaomi.com/pass/serviceLoginAuth2", data={
            "sid": "xiaomiio", "_json": "true",
            "qs": d.get("qs"), "callback": d.get("callback"),
            "_sign": d.get("_sign"), "user": EMAIL, "hash": pwd_hash,
        }, allow_redirects=False)
        d2 = json.loads(r2.text.replace("&&&START&&&", ""))
        print(f"  Attempt {attempt+1}: result={d2.get('result')}, location={bool(d2.get('location'))}")

        if d2.get("location"):
            return await finish_login(s, d2)

        await asyncio.sleep(3)

    print("  Verification did not clear. Aborting.")


async def finish_login(session, data2):
    location = data2["location"]
    session.get(location, allow_redirects=False)
    service_token = session.cookies.get("serviceToken")
    user_id = str(data2.get("userId"))

    if not service_token:
        print("  No serviceToken after redirect")
        return

    print(f"\n{'='*50}")
    print(f"userId: {user_id}")
    print(f"serviceToken: {service_token}")
    print(f"{'='*50}\n")

    for server in ["us", "de", "sg", "i2", "cn"]:
        url = f"https://{server}.api.io.mi.com/app/home/device_list" if server != "cn" else "https://api.io.mi.com/app/home/device_list"
        try:
            r = session.post(url,
                data={"data": json.dumps({"getVirtualModel": False, "getHuamiDevices": 0})},
                cookies={"userId": user_id, "serviceToken": service_token},
                headers={"x-xiaomi-protocal-flag-cli": "PROTOCAL-HTTP2"},
                timeout=10)
            devs = r.json()
            if devs.get("result") and devs["result"].get("list"):
                print(f"\n=== Devices in {server} ===")
                for d in devs["result"]["list"]:
                    print(f"  name: {d.get('name')}")
                    print(f"  model: {d.get('model')}")
                    print(f"  ip: {d.get('localip')}")
                    print(f"  token: {d.get('token')}")
                    print(f"  did: {d.get('did')}")
                    print()
            else:
                print(f"{server}: {devs.get('message', 'no devices')}")
        except Exception as e:
            print(f"{server}: {e}")


if __name__ == "__main__":
    asyncio.run(main())
