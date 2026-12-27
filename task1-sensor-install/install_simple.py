import os, sys, time, socket, hashlib, subprocess
from falconpy import SensorDownload, Hosts

# 1. Settings: secrets come from environment variables, CID/token can also be passed as arguments
client_id = os.getenv("FALCON_CLIENT_ID")
client_secret = os.getenv("FALCON_CLIENT_SECRET")
cid = sys.argv[1] if len(sys.argv) > 1 else os.getenv("FALCON_CID")
token = sys.argv[2] if len(sys.argv) > 2 else os.getenv("FALCON_TOKEN")
if not (client_id and client_secret and cid):
    print("FAIL: missing API credentials or CID")
    sys.exit(1)

# 2. Download the N-1 Windows installer and check its hash
sd = SensorDownload(client_id=client_id, client_secret=client_secret)
installers = sd.get_combined_sensor_installers_by_query_v2(
    filter="platform:'windows'", sort="version|desc", limit=2)["body"]["resources"]
sha = installers[-1]["sha256"]
data = sd.download_sensor_installer_v2(id=sha)
if hashlib.sha256(data).hexdigest() != sha.lower():
    print("FAIL: installer hash does not match")
    sys.exit(2)
open("WindowsSensor.exe", "wb").write(data)
print("Installer downloaded and verified")

# 3. Silent install
cmd = ["WindowsSensor.exe", "/install", "/quiet", "/norestart", f"CID={cid}"]
if token:
    cmd.append(f"ProvToken={token}")
print("Installing...")
result = subprocess.run(cmd).returncode
if result != 0:
    print(f"FAIL: installer exit code {result}")
    sys.exit(3)

# 4. Wait up to 15 minutes for the service to run and the host to show up in Falcon
hosts = Hosts(client_id=client_id, client_secret=client_secret)
for attempt in range(90):
    service = subprocess.run(["sc", "query", "CSFalconService"], capture_output=True, text=True).stdout
    found = hosts.query_devices_by_filter(filter=f"hostname:'{socket.gethostname()}'")["body"]["resources"]
    if "RUNNING" in service and found:
        print(f"SUCCESS: CSFalconService is RUNNING and the host checked in (AID {found[0]})")
        sys.exit(0)
    time.sleep(10)

print("FAIL: service not running or host did not check in")
sys.exit(4)
