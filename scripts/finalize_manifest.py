#!/usr/bin/env python3
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "evidence" / "geraldo" / "day-01" / "manifest.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def get_git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception:
        return "NO_GIT_COMMIT_YET"


def main():
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    data["source_commit"] = get_git_commit()
    data["generated_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    readme = ROOT / data["index_file"]["path"]
    data["index_file"]["sha256"] = sha256_file(readme) if readme.exists() else "MISSING"

    for ch in data["chapters"]:
        ch_dir = ROOT / ch["chapter"]
        known_paths = set()
        for art in ch["artifacts"]:
            p = ROOT / art["path"]
            known_paths.add(art["path"])
            art["sha256"] = sha256_file(p) if p.exists() else "MISSING"

        if ch_dir.exists():
            for f in sorted(ch_dir.iterdir()):
                if f.is_file():
                    rel = f"{ch['chapter']}/{f.name}"
                    if rel not in known_paths:
                        ch["artifacts"].append({
                            "path": rel,
                            "type": f.suffix.lstrip(".") or "file",
                            "sha256": sha256_file(f),
                        })

    MANIFEST_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "
", encoding="utf-8")
    print(f"Manifest berhasil diperbarui: {MANIFEST_PATH}")
    print(f"source_commit: {data['source_commit']}")


if __name__ == "__main__":
    main()
