#!/usr/bin/env python3
"""
env_doctor.py — EnvDoctor (SudarshanTechLabs)

Checks the dev toolchain is present and reports each version, flagging what's missing.
Stdlib only.

Usage:
  python3 env_doctor.py            # full report
  python3 env_doctor.py --quiet    # only show missing / problems
"""
import re
import sys
import shutil
import argparse
import subprocess

G, Y, R, W, B, DIM = "\033[32m", "\033[33m", "\033[31m", "\033[0m", "\033[1m", "\033[90m"

# (label, executable, version args, required?)
TOOLS = [
    ("git",        "git",         ["--version"],  True),
    ("gh CLI",     "gh",          ["--version"],  True),
    ("Python 3",   "python3",     ["--version"],  True),
    ("Node",       "node",        ["--version"],  True),
    ("npm",        "npm",         ["--version"],  True),
    ("Ruby",       "ruby",        ["--version"],  False),
    ("Java",       "java",        ["-version"],   False),
    ("Swift",      "swift",       ["--version"],  False),
    ("Xcode",      "xcodebuild",  ["-version"],   False),
    ("CocoaPods",  "pod",         ["--version"],  False),
    ("adb",        "adb",         ["version"],    False),
    ("Homebrew",   "brew",        ["--version"],  False),
]


def printable(text: str) -> str:
    """Drop control characters (ANSI escapes etc.) from tool output before printing it."""
    return "".join(c for c in text if c.isprintable())


def version_of(exe: str, args: list) -> tuple:
    """Return (works, text). works is False on a non-zero exit or no version number
    (e.g. the macOS java/xcodebuild stubs), and text is then the first output line."""
    try:
        r = subprocess.run([exe] + args, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return False, ""
    out = (r.stdout + "\n" + r.stderr).strip()
    first = printable(next((l for l in out.splitlines() if l.strip()), ""))
    m = re.search(r'(\d+\.\d+(\.\d+)?)', first)
    if r.returncode == 0 and m:
        return True, m.group(1)
    return False, first[:60]


def main():
    if "--about" in sys.argv:
        print("\n  EnvDoctor v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
              "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")
        return
    ap = argparse.ArgumentParser(description="EnvDoctor — dev toolchain check")
    ap.add_argument("--quiet", action="store_true", help="only show missing/problems")
    a = ap.parse_args()

    print(f"\n{B}  EnvDoctor — dev toolchain{W}\n")
    missing_required = 0
    for label, exe, args, required in TOOLS:
        path = shutil.which(exe)
        if not path:
            if required:
                missing_required += 1
                print(f"  {R}✗ {label:<12} MISSING (required){W}")
            elif not a.quiet:
                print(f"  {Y}– {label:<12} not installed{W}")
            continue
        works, ver = version_of(exe, args)
        if not works:
            print(f"  {Y}⚠ {label:<12} found but not working: {ver or 'no output'}{W}")
        elif not a.quiet:
            print(f"  {G}✓{W} {label:<12} {ver}")

    # Xcode toolchain sanity (common indie-dev breakage)
    xsel = shutil.which("xcode-select")
    if xsel and not a.quiet:
        try:
            p = subprocess.run(["xcode-select", "-p"], capture_output=True, text=True, timeout=10).stdout.strip()
            print(f"  {DIM}  xcode-select path: {printable(p) or 'unset'}{W}")
        except (OSError, subprocess.TimeoutExpired):
            pass

    print()
    if missing_required:
        print(f"  {R}{missing_required} required tool(s) missing.{W}\n")
        sys.exit(1)
    print(f"  {G}All required tools present.{W}\n")


if __name__ == "__main__":
    main()
