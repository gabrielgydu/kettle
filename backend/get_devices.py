import json
import os
from dotenv import load_dotenv
from micloud.micloud import MiCloud

load_dotenv()

# Manually set the tokens we extracted
mc = MiCloud.__new__(MiCloud)
mc.user_id = os.getenv("XIAOMI_USER_ID", "")
mc.service_token = os.getenv("XIAOMI_SERVICE_TOKEN", "")
mc.ssecurity = os.getenv("XIAOMI_SSECURITY", "")
mc.locale = "en"
mc.timezone = "America/Sao_Paulo"
mc.default_server = "us"
mc.agent_id = "ABCDEFGHIJKLM"
mc.client_id = "abcdef"
mc.session = None

# Need to init session
mc._init_session()

for country in ["us", "de", "sg", "i2", "cn"]:
    try:
        devices = mc.get_devices(country=country)
        if devices:
            print(f"\n=== Devices in {country} ===")
            for d in devices:
                print(f"  name: {d.get('name')}")
                print(f"  model: {d.get('model')}")
                print(f"  ip: {d.get('localip')}")
                print(f"  token: {d.get('token')}")
                print(f"  did: {d.get('did')}")
                print()
    except Exception as e:
        print(f"{country}: {type(e).__name__}: {e}")
