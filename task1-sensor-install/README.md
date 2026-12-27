# Task 1: Installing the sensor with a script

## The task

Write a script that installs the Falcon sensor silently on a Windows machine and confirms it works.

## The script

[install_simple.py](install_simple.py), in Python with falconpy. Run it from an Administrator PowerShell:

```powershell
setx FALCON_CLIENT_ID "<client_id>"
setx FALCON_CLIENT_SECRET "<secret>"
setx FALCON_CID "<ccid>"
# open a new Administrator PowerShell, then:
python install_simple.py
```

## How it works

The script logs in to the Falcon API, picks the installer one version behind the latest (N-1), downloads it and checks the SHA256 before running anything. Then it installs silently with the CID (and an installation token if there is one), waits up to 15 minutes for CSFalconService to run and checks through the API that the host showed up. Every failure has its own exit code, 0 means it worked.

The secrets come from environment variables, so they don't end up in the shell history or in Falcon's CommandLine field.

The install output screenshot is from my first, longer version of the script.

## Screenshots

![Install output](../docs/screenshots/task1-install_output.png)
![Installation token](../docs/screenshots/task1-install-token.png)
![Host in the console](../docs/screenshots/task1-host_management.png)
