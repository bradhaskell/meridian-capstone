"""Check that the Census API key has not leaked into anything Git would commit.

Loads CENSUS_API_KEY from the repo-root .env the same way
census_counties.py does, then searches for that exact value in:

1. every file Git would commit now, tracked or untracked (respecting
   .gitignore), and
2. every file version and commit message in the full Git history
   (all branches and tags).

Prints file names and commit IDs only. The key itself is never printed
and never passed to another program on a command line.
Exits 1 if the key is found anywhere, 0 if not.
"""

import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=REPO_ROOT, check=True, capture_output=True
    ).stdout


def check_working_tree(key: bytes) -> list[str]:
    """Files Git would commit: tracked plus untracked-but-not-ignored."""
    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    hits = []
    for raw in sorted(set(names.split(b"\0")) - {b""}):
        path = REPO_ROOT / os.fsdecode(raw)
        if path.is_file() and key in path.read_bytes():
            hits.append(os.fsdecode(raw))
    return hits


def read_objects(object_ids: list[str]) -> dict[str, bytes]:
    """Read many Git objects in one `git cat-file --batch` call."""
    out = subprocess.run(
        ["git", "cat-file", "--batch"],
        cwd=REPO_ROOT, check=True, capture_output=True,
        input="".join(f"{oid}\n" for oid in object_ids).encode(),
    ).stdout
    contents, pos = {}, 0
    for oid in object_ids:
        end = out.index(b"\n", pos)
        size = int(out[pos:end].split()[2])
        contents[oid] = out[end + 1 : end + 1 + size]
        pos = end + 1 + size + 1  # skip trailing newline
    return contents


def check_history(key: bytes) -> tuple[int, list[tuple[str, str]]]:
    """Return (commits searched, [(commit ID, file name or 'commit message')])."""
    commits = git("rev-list", "--all").decode().split()
    blob_locations: dict[str, list[tuple[str, str]]] = {}
    for commit in commits:
        for entry in git("ls-tree", "-r", "-z", commit).split(b"\0"):
            if not entry:
                continue
            meta, name = entry.split(b"\t", 1)
            _mode, kind, oid = meta.decode().split()
            if kind == "blob":
                blob_locations.setdefault(oid, []).append((commit, os.fsdecode(name)))

    objects = read_objects(commits + list(blob_locations))
    hits = []
    for commit in commits:
        if key in objects[commit]:
            hits.append((commit, "commit message or author fields"))
    for oid, places in blob_locations.items():
        if key in objects[oid]:
            hits.extend(places)
    return len(commits), sorted(set(hits))


def main() -> None:
    load_dotenv(REPO_ROOT / ".env")
    key = os.getenv("CENSUS_API_KEY")
    if not key:
        sys.exit("CENSUS_API_KEY is not set in .env. Nothing was checked.")
    key_bytes = key.encode()

    tree_hits = check_working_tree(key_bytes)
    commit_count, history_hits = check_history(key_bytes)

    print("Files Git would commit now:")
    print("  " + ("\n  ".join(tree_hits) if tree_hits else "key not found"))
    print(f"Git history ({commit_count} commits, all branches and tags):")
    if history_hits:
        for commit, name in history_hits:
            print(f"  {commit}  {name}")
    else:
        print("  key not found")

    sys.exit(1 if tree_hits or history_hits else 0)


if __name__ == "__main__":
    main()
