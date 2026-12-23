import json
import sys
from pathlib import Path

import validate_entry


def main():
    folder = Path(__file__).parent
    path = folder.joinpath("openfox_entry.json")
    data = validate_entry.load_entry(path)
    errors = validate_entry.validate_entry(data)
    if errors:
        for error in errors:
            print(error)
        return 1
    if not isinstance(data.get("name"), str) or not data.get("name").strip():
        print("name check failed")
        return 1
    if not isinstance(data.get("url"), str) or not data.get("url").strip():
        print("url check failed")
        return 1
    if not data.get("url").startswith("https://"):
        print("url scheme check failed")
        return 1
    if not isinstance(data.get("purpose"), str) or not data.get("purpose").strip():
        print("purpose check failed")
        return 1
    print("openfox_entry.json: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
