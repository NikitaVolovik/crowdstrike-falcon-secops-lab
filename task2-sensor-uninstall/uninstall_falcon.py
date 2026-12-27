import os, sys, time, glob, socket, subprocess
from falconpy import Hosts, SensorUpdatePolicy

# 1. Settings: API credentials from environment variables, hostname from argument or this computer
client_id = os.getenv("FALCON_CLIENT_ID")
client_secret = os.getenv("FALCON_CLIENT_SECRET")
hostname = sys.argv[1] if len(sys.argv) > 1 else socket.gethostname()
if not (client_id and client_secret):
    print("FAIL: missing API credentials")
    sys.exit(1)
creds = dict(client_id=client_id, client_secret=client_secret)
if os.getenv("FALCON_BASE_URL"):
    creds["base_url"] = os.getenv("FALCON_BASE_URL")

# 2. Find the host's AID by hostname (newest record if there are several)
hosts = Hosts(**creds)
r = hosts.query_devices_by_filter(filter=f"hostname:'{hostname}'", sort="last_seen.desc", limit=1)
if r["status_code"] != 200 or not r["body"]["resources"]:
    print(f"FAIL: no host found with hostname {hostname}")
    sys.exit(2)
aid = r["body"]["resources"][0]
version = hosts.get_device_details(ids=aid)["body"]["resources"][0]["agent_version"]
print(f"Found host {hostname}, AID {aid}, sensor {version}")

# 3. Get the uninstall (maintenance) token for this host
r = SensorUpdatePolicy(**creds).reveal_uninstall_token(device_id=aid, audit_message="SecOps lab: uninstall via API")
if r["status_code"] != 200:
    print(f"FAIL: could not get uninstall token: {r['body'].get('errors')}")
    sys.exit(3)
token = r["body"]["resources"][0]["uninstall_token"]
print(f"Uninstall token retrieved: {token[:2]}{'*' * (len(token) - 2)}")

# 4. Find an uninstaller that is already on the machine (nothing to download):
#    first the sensor's own cached installer (what CrowdStrike's official uninstall script uses),
#    otherwise CsUninstallTool.exe if it was placed next to this script
cache = r"C:\ProgramData\Package Cache"
cached = (glob.glob(cache + r"\**\WindowsSensor*.exe", recursive=True)
          + glob.glob(cache + r"\**\FalconSensor_Windows*.exe", recursive=True))
tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), "CsUninstallTool.exe")
if cached:
    uninstaller = max(cached, key=os.path.getmtime)
    cmd = [uninstaller, "/uninstall", "/quiet", f"MAINTENANCE_TOKEN={token}"]
elif os.path.exists(tool):
    uninstaller = tool
    cmd = [tool, f"MAINTENANCE_TOKEN={token}", "/quiet"]
else:
    print("FAIL: no uninstaller found (Package Cache or CsUninstallTool.exe)")
    sys.exit(4)
print(f"Using uninstaller: {uninstaller}")

# 5. Silent uninstall with the token
print("Uninstalling...")
result = subprocess.run(cmd).returncode
if result != 0:
    hint = " (106 = valid maintenance token required)" if result == 106 else ""
    print(f"FAIL: uninstall exit code {result}{hint}")
    sys.exit(5)

# 6. Check the service is gone (wait up to 5 minutes)
for attempt in range(30):
    service = subprocess.run(["sc", "query", "CSFalconService"], capture_output=True, text=True).stdout
    if "1060" in service or "does not exist" in service:
        print("CSFalconService removed")
        break
    time.sleep(10)
else:
    print("FAIL: CSFalconService still exists")
    sys.exit(6)

# 7. Hide the host in the Falcon console
r = hosts.perform_action(action_name="hide_host", ids=[aid])
if r["status_code"] not in (200, 202):
    print(f"FAIL: could not hide host: {r['body'].get('errors')}")
    sys.exit(7)
print(f"SUCCESS: sensor uninstalled and host {aid} hidden from the console")
sys.exit(0)
