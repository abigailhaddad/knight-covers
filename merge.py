"""Fold results from other runs into this folder: merge.py folder ... (each may hold covers/, families/, exact.json).
Covers are rechecked and kept only if smaller; families only if every checked size covers."""
import json
import sys
from pathlib import Path

import boards
import build
from verify import check, family_boards

HERE = Path(__file__).parent


def main():
    kept = 0
    (HERE / "families").mkdir(exist_ok=True)
    exact_file = HERE / "exact.json"
    exact = json.loads(exact_file.read_text()) if exact_file.exists() else {}
    for folder in map(Path, sys.argv[1:]):
        for p in sorted(folder.glob("covers/*.txt")):
            kept += boards.save([[int(ch == "N") for ch in line] for line in p.read_text().split()])
        for p in sorted(folder.glob("families/*.txt")):
            if all(not check(b)[2] for b in family_boards(p.read_text())):
                (HERE / "families" / p.name).write_text(p.read_text())
        if (folder / "exact.json").exists():
            for name, v in json.loads((folder / "exact.json").read_text()).items():
                if "knights" in v or "knights" not in exact.get(name, {}) and v["tried"] > exact.get(name, {}).get("tried", 0):
                    exact[name] = v
    exact_file.write_text(json.dumps(exact, indent=0, sort_keys=True) + "\n")
    print(f"{kept} smaller covers")
    build.publish()


if __name__ == "__main__":
    main()
