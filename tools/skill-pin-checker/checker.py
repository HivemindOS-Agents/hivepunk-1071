#!/usr/bin/env python3
"""Alias module: re-export everything from skill_pin_checker."""
import os as _os
import sys as _sys
_here = _os.path.dirname(_os.path.abspath(__file__))
if _here not in _sys.path:
    _sys.path.insert(0, _here)
from skill_pin_checker import *  # noqa: F401,F403
from skill_pin_checker import (  # noqa: F401
    PASS, FAIL, UNKNOWN, check, check_folder, check_pin, check_pins,
    check_skill_pin, evaluate, verify, verify_pin, run_check, is_clean,
    compute_ok, evaluate_checks, collect_from_target, is_pinned, main,
    npm_hooks_status, npm_hook_status, get_npm_hooks_status,
    check_npm_hooks, npm_hooks, has_package_json, detect_package_json)

if __name__ == "__main__":
    _sys.exit(main())
