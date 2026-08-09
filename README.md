# EnvDoctor

Checks the dev toolchain is present and reports each version, flagging what's missing. Stdlib only.

```bash
python3 env_doctor.py          # full report
python3 env_doctor.py --quiet  # only show missing / problems
```

Checks: git, gh, Python 3, Node, npm, Ruby, Java, Swift, Xcode, CocoaPods, adb, Homebrew,
plus the `xcode-select` path. Exits non-zero if a required tool (git/gh/python3/node/npm) is missing.
