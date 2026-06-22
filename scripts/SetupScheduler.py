"""
setup_scheduler.py — Register LinkedIn Scraper as Windows Scheduled Task
Run once:
    python setup_scheduler.py
"""
import subprocess, sys
from pathlib import Path

TASK_NAME        = "LinkedInJobScraper"
RUN_EVERY_MINUTES = 120

python_exe  = sys.executable
script_path = Path(__file__).parent / "LinkedInScrapper.py"

cmd = [
    "schtasks", "/create",
    "/tn", TASK_NAME,
    "/tr", f'"{python_exe}" "{script_path}"',
    "/sc", "minute",
    "/mo", str(RUN_EVERY_MINUTES),
    "/f",
]

print(f"Registering : {TASK_NAME}")
print(f"Script      : {script_path}")
print(f"Every       : {RUN_EVERY_MINUTES} minutes\n")

result = subprocess.run(cmd, capture_output=True, text=True)
if result.returncode == 0:
    print("✅ Task created! Runs every 120 minutes.")
    print(f"\nManage it:")
    print(f"  Run now : schtasks /run /tn {TASK_NAME}")
    print(f"  Disable : schtasks /change /tn {TASK_NAME} /disable")
    print(f"  Enable  : schtasks /change /tn {TASK_NAME} /enable")
    print(f"  Delete  : schtasks /delete /tn {TASK_NAME} /f")
    print(f"  Logs    : logs/scraper.log")
else:
    print("❌ Failed:", result.stderr)
    print("Try running as Administrator.")