"""Runs the game's automatic tests in Godot, without a window.

Run from anywhere inside the repo: python Tools/test_game.py [part of a test name]
It uses the GODOT environment variable, or a program called "godot" on the PATH.
Exits with 1 if a test fails or a script has an error.
"""

import os
import subprocess
import sys
from pathlib import Path

GAME = Path(__file__).resolve().parent.parent / "Game"
SECONDS_ALLOWED = 600


def run_godot(*args):
    """Returns everything Godot printed, and shows it."""
    command = [os.environ.get("GODOT", "godot"), "--headless", "--path", str(GAME), *args]
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            encoding="utf-8", errors="replace", timeout=SECONDS_ALLOWED)
    return result.returncode, result.stdout


def main():
    # A new copy has to import its files before scripts can find each other.
    _, imported = run_godot("--import")
    code, output = run_godot("--fixed-fps", "60", "-s", "res://tests/run_tests.gd", "--", *sys.argv[1:])
    print(output)
    # Godot can report success although a script has an error, so read what it printed too.
    broken = [line for line in (imported + output).splitlines() if "SCRIPT ERROR" in line or "Parse Error" in line]
    for line in broken:
        print(f"PROBLEM  {line.strip()}")
    return 1 if code != 0 or broken or "RESULT" not in output else 0


if __name__ == "__main__":
    sys.exit(main())
