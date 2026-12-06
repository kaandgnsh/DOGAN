"""Create an audited local Research Preview snapshot without version history."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import os
import re
import stat
import subprocess
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_ROOT = "DOGAN-research-preview-review"
ROOT_FILES = {
    ".gitignore", "ARCHITECTURE_DECISIONS.md", "AUTHORS.md", "CHANGELOG.md", "CITATION.cff",
    "CONTRIBUTING.md", "CONTRIBUTIONS.md", "EXPERIMENT_REGISTRY.md", "GOVERNANCE.md",
    "KNOWN_LIMITATIONS.md", "LICENSE", "MILESTONE_STATUS.md", "NOTICE", "OPEN_QUESTIONS.md",
    "PROJECT_CHARTER.md", "README.md", "README.tr.md", "RESEARCH_DECISIONS.md", "SECURITY.md",
    "pyproject.toml", "uv.lock", "publication/PUBLICATION_PLAN.md", "publication/QUALITY_GATE.md",
    "publication/VOLUNTEER_EVALUATION_PROTOCOL.md",
}
TREES = {"docs", "paper", "protocols", "research", "scripts", "src", "tests"}
BLOCKED_PARTS = {"private", "secrets", "__pycache__", ".git", ".venv", ".hypothesis"}
KEY_PATTERN = re.compile(
    rb"sk-or-v1-[a-f0-9]{32,}|ghp_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{30,}"
    rb"|-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----",
)


def collect() -> dict[str, tuple[bytes, int]]:
    git_names = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=ROOT,
    )
    names = sorted({os.fsdecode(item) for item in git_names.split(b"\0") if item})
    result = {}
    for name in names:
        rel = Path(name)
        if name not in ROOT_FILES and rel.parts[0] not in TREES:
            continue
        if (BLOCKED_PARTS.intersection(rel.parts) or rel.name.startswith(".env")
                or rel.suffix == ".seed" or ".private." in rel.name):
            raise ValueError(f"private or generated entry in the selected tree: {name}")
        source = ROOT / rel
        if source.is_symlink() or not source.resolve().is_relative_to(ROOT):
            raise ValueError(f"unsupported link in preview tree: {name}")
        if source.is_file():
            result[name] = (source.read_bytes(), 0o755 if source.stat().st_mode & stat.S_IXUSR else 0o644)
    required = ROOT_FILES | {"src/dogan/adapters/FREE_MODEL_REGISTRY.json", "protocols/PROTOCOL_v0.1.md"}
    if missing := required.difference(result):
        raise ValueError(f"preview is missing required files: {', '.join(sorted(missing))}")
    return result


def audit(files: dict[str, tuple[bytes, int]]) -> None:
    data_dir = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    seed_values = {part for path in (data_dir / "dogan" / "private").glob("*.seed")
                   for part in path.read_bytes().split() if len(part) >= 32}
    for name, (data, _) in files.items():
        if KEY_PATTERN.search(data) or any(value in data for value in seed_values):
            raise ValueError(f"credential or private seed material in preview entry: {name}")
    index = dict(line.split("\t")[:2] for line in files["research/sources.tsv"][0].decode().splitlines()
                 if line.strip() and not line.startswith("#"))
    abstracts = json.loads(files["research/literature/abstracts.json"][0])
    if any(record.get("abstract") and index.get(key) != "arxiv" for key, record in abstracts.items()):
        raise ValueError("preview contains a non-arXiv abstract")


def write_archive(out: Path, files: dict[str, tuple[bytes, int]]) -> None:
    manifest = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n"
                       for name, (data, _) in sorted(files.items()))
    members = {**files, "MANIFEST.sha256": (manifest.encode(), 0o644)}
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as scratch:
        staged = Path(scratch) / "snapshot.tar.gz"
        with staged.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as zipped:
            with tarfile.open(fileobj=zipped, mode="w") as archive:
                for name, (data, mode) in sorted(members.items()):
                    entry = tarfile.TarInfo(f"{ARCHIVE_ROOT}/{name}")
                    entry.size = len(data)
                    entry.mode = mode
                    archive.addfile(entry, io.BytesIO(data))
        os.link(staged, out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f"output already exists: {args.out}")
    files = collect()
    audit(files)
    write_archive(args.out, files)
    print(f"Local review snapshot: {args.out} ({len(files)} files plus checksum manifest)")


if __name__ == "__main__":
    main()
