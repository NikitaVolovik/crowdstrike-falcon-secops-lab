# CrowdStrike Falcon EDR Lab

My work on a CrowdStrike Falcon admin lab: deploying and removing the sensor with scripts, hardening the prevention policy, Device Control, scans, a Custom IOA rule and a tight exclusion.

This page has the whole lab. Tasks 1 and 2 have their own folder with the script, since they're the only ones with code.

## Play the lab

The whole lab as a small tower defense game: each task is a tower on the way to my endpoint, and each one stops the threat that task is about. Below the game, every task is explained.

[![Play the lab](https://img.shields.io/badge/%E2%96%B6%20%20Play%20the%20lab-e3262f?style=for-the-badge)](https://nikitavolovik.github.io/crowdstrike-falcon-secops-lab/)

## Setup

- Windows 11 VM in VirtualBox, with snapshots before every risky step.
- An API client with only the scopes the scripts need. Secrets live in environment variables, never in the code or this repo.
- Hostnames, IDs and company details are blurred in all screenshots.

## 1. Sensor install with a script

A short Python script (falconpy) that downloads the N-1 Windows installer, verifies its SHA256, installs silently with the CID, then confirms the service is running and the host checked in to the cloud. Every failure has its own exit code.

- Secrets come from environment variables, so they don't land in shell history or in Falcon's CommandLine field.
- No installer runs before its hash matches.

![Install output](docs/screenshots/task1-install_output.png)
![Installation token](docs/screenshots/task1-install-token.png)
![Host in the console](docs/screenshots/task1-host_management.png)

The script and how to run it: [task1-sensor-install](task1-sensor-install/README.md)

## 2. Sensor uninstall through the API

Log in, get the maintenance token, uninstall with it, hide the host.

- Uninstall protection turned on through a sensor update policy scoped to my VM.
- My Python version got the token but Falcon blocked the uninstall itself, twice.
- CrowdStrike's official falcon_windows_uninstall.ps1 did all four steps from PowerShell. My guess is Falcon treats python.exe launching an uninstall as suspicious.

![My Python version, blocked](docs/screenshots/task2-python-uninstall.png)
![Official script output](docs/screenshots/task2-uninstall_output.png)
![Host moved to Hidden hosts](docs/screenshots/task2-hidden_host.png)

The scripts and the commands: [task2-sensor-uninstall](task2-sensor-uninstall/README.md)

## 3. Prevention policy

A Windows prevention policy at best practice: sensor tamper prevention, extra visibility, quarantine, execution blocking, exploit mitigation, ransomware protection and advanced remediation all on.

- Machine learning: Detection Aggressive, Prevention Moderate. I see everything early and only block what the models are sure about, so false positives can be tuned before they break anything.
- Adware & PUP: Moderate on both, since PUPs cause the most false positives.
- Best practice I followed: [CrowdStrike: preventing malware with Falcon machine learning](https://www.crowdstrike.com/blog/tech-center/prevent-malware-falcon-host-machine-learning/)

![Policy and host group](docs/screenshots/task3-1-policy-summary-and-host-group.png)
![Lab host group, one host](docs/screenshots/task3-7-lab-host-group.png)
![Execution blocking](docs/screenshots/task3-2-execution-blocking.png)
![Exploit mitigation](docs/screenshots/task3-3-exploit-mitigation.png)
![Ransomware](docs/screenshots/task3-4-ransomware.png)
![Remediation](docs/screenshots/task3-5-remediation.png)
![ML sliders](docs/screenshots/task3-6-machine-learning-sliders.png)

## 4. Device Control

USB storage blocked by default, one approved stick allowed by vendor ID, product ID and serial.

- Audio/Video, Imaging, Mobile, Printer and Wireless also fully blocked (USB Bluetooth falls under Wireless).
- Custom message: "This USB device is blocked by company security policy. If you need it for work, please contact the IT helpdesk."
- Tested both ways: the stick was blocked with the message, then opened and took a test file after the exception.

![Device Control policy](docs/screenshots/task4-1-policy-main-view.png)
![Approved USB exception](docs/screenshots/task4-2-mass-storage-exception.png)
![Block message](docs/screenshots/task4-4-block-notification.png)
![Block history](docs/screenshots/task4-3-device-block-history.png)
![Approved USB write test](docs/screenshots/task4-5-approved-device-write-test.png)
![Assigned to my lab host group](docs/screenshots/task4-6-assigned-host-group.png)

## 5. On-demand and scheduled scans

- On-demand scanning turned on in my prevention policy, with the same slider levels as real-time protection.
- Weekly full scan every Sunday at 02:00, low CPU, on my lab host group only.
- Immediate scan of the whole VM: about 17 minutes, 30,825 executables scanned, no detections.
- EICAR: skipped as an unsupported file. Falcon's scan uses machine learning on executables, not signatures.
- Real detection with a harmless ML test executable: caught and quarantined.

![On-demand scan sliders](docs/screenshots/task5-1-on-demand-scan-sliders.png)
![Scheduled scan list](docs/screenshots/task5-2-scheduled-scan.png)
![Weekly scheduled scan](docs/screenshots/task5-5-scheduled-scan-details.png)
![Immediate scan result](docs/screenshots/task5-3-immediate-scan-result.png)
![Scan detection](docs/screenshots/task5-4-scan-detection.png)

## 6. Custom IOA rule

A Process Creation rule that kills cmd.exe when its parent is winword.exe, severity High, enabled and assigned only to my prevention policy.

- Regex .\*\\\\cmd\\.exe and .\*\\\\winword\\.exe, checked with the console's pattern tester including the uppercase Word path.
- No licensed Word on the VM, so no live macro test.
- My shortcut test (PowerShell copied as winword.exe) got caught first: High, Masquerading (T1036), file quarantined. A nice bonus showing the prevention policy works.

![Custom IOA rule](docs/screenshots/task6-1-rule-group-and-rule.png)
![Rule expressions](docs/screenshots/task6-5-rule-expressions.png)
![Assigned to my prevention policy](docs/screenshots/task6-2-assigned-prevention-policy.png)
![Masquerading detection](docs/screenshots/task6-3-masquerading-detection.png)
![Masquerading detection details](docs/screenshots/task6-4-masquerading-detection-details.png)

## 7. Exclusion

A Machine Learning exclusion for one vendor updater that the ML engine flags at every boot.

- ML exclusion, because the alert comes from ML. A Sensor Visibility exclusion would blind Falcon to the file completely, and an IOA exclusion wouldn't stop an ML detection.
- The exact file path, not the folder, tested in the console: the real file matches and another file in the same folder doesn't.
- Before and after with a harmless ML test file: two copies of the same file in the excluded folder, evil.exe got caught and UpdaterClient.exe didn't.
- Scoped to my lab host group only. C:\Windows\Temp is writable by any user, so in production I'd push the vendor to install under Program Files.

![Exclusion in the list](docs/screenshots/task7-1-exclusion-in-list.png)
![Exclusion settings and pattern test](docs/screenshots/task7-2-exclusion-settings-and-pattern-test.png)
![Before: evil.exe caught](docs/screenshots/task7-3-before-detected-in-temp.png)
![After: UpdaterClient.exe skipped](docs/screenshots/task7-4-after-excluded-file-skipped.png)

## Final summary and reflection

### What I Learned

In this task, I learned about deploying a Falcon sensor using a Python script and then removing it using the API with the maintenance token.
On top of that, I built some policies such as: prevention, device control (with a single approved USB), on-demand and scheduled scans, a custom IOA, and an ML exclusion.

The biggest thing I understood is how policies actually reach a host, how host groups decide who gets a policy, and how precedence decides which one wins. I also learned the difference between ML, IOA, and sensor visibility, which changes everything about how you write an exclusion.

### What I got stuck on

- My Python uninstall got blocked by Falcon twice. I tried fixing it through AI and an old reddit post but the thing that worked was CrowdStrike's official PowerShell script. Uninstall protection did its job even with a valid token.
- My Custom IOA test with a renamed PowerShell got caught as masquerading before the rule could fire. And without licensed Word, I couldn't run the real test.

### What I would do differently in production

- Go straight to CrowdStrike's official uninstall script instead of fighting uninstall protection with my own Python version.
- Document in the repo from day one instead of starting in a Word file and moving everything over later.
- Read the full deliverables list before starting. I missed a few required screenshots and had to go back for them.
