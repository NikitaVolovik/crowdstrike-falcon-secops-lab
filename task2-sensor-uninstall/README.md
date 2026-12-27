# Task 2: Removing the sensor through the API

## The task

Write a script that logs in to the API, gets the host's maintenance token, uninstalls the sensor with it and hides the host in the console. Uninstall protection has to be on, so first I turned it on in my own sensor update policy, scoped only to my lab VM.

## The script

[uninstall_falcon.py](uninstall_falcon.py), in Python with falconpy. It found the host and got the token, but Falcon blocked the uninstall itself, twice. What worked was CrowdStrike's official script:

```powershell
Invoke-WebRequest -Uri https://raw.githubusercontent.com/crowdstrike/falcon-scripts/v1.14.0/powershell/install/falcon_windows_uninstall.ps1 -OutFile C:\Lab\falcon_windows_uninstall.ps1
cd C:\Lab
powershell -ExecutionPolicy Bypass -File .\falcon_windows_uninstall.ps1 -FalconClientId $env:FALCON_CLIENT_ID -FalconClientSecret $env:FALCON_CLIENT_SECRET -RemoveHost -FalconDebug
```

## How it works

Both are built for the same four steps: log in to the API, get the maintenance token, uninstall with it and hide the host. In the official script's run: login 201, token 200 (never printed), uninstall exit code 0, host hidden. My guess is that Falcon sees python.exe starting a sensor uninstall as suspicious, while the PowerShell script passed. A valid token isn't enough if the process tree looks wrong.

## Screenshots

![My Python version, blocked](../docs/screenshots/task2-python-uninstall.png)
![Official script output](../docs/screenshots/task2-uninstall_output.png)
![Host moved to Hidden hosts](../docs/screenshots/task2-hidden_host.png)
