"""Profile I/O: load, save, merge, and manifest management."""

import hashlib
import json
import re
from pathlib import Path

from write_like_me.analysis.profile_schema import StyleProfile

DATA_DIR = Path.home() / ".local" / "share" / "write-like-me"
PROFILES_DIR = DATA_DIR / "profiles"
PROFILE_PATH = DATA_DIR / "style-profile.json"
MANIFEST_PATH = DATA_DIR / "samples.manifest.json"

_PROFILE_NAME_RE = re.compile(r"^[a-zA-Z0-9_-]+$")


def _validate_profile_name(name: str) -> None:
    if not _PROFILE_NAME_RE.match(name):
        raise ValueError(
            f"Invalid profile name '{name}'. "
            "Use only letters, numbers, hyphens, and underscores."
        )


def _profile_dir(profile_name: str | None = None) -> Path:
    """Return the directory for a given profile name, or DATA_DIR for default."""
    if profile_name:
        _validate_profile_name(profile_name)
        return PROFILES_DIR / profile_name
    return DATA_DIR


def profile_path(profile_name: str | None = None) -> Path:
    """Return the path to the style-profile.json for a given profile."""
    return _profile_dir(profile_name) / "style-profile.json"


def manifest_path(profile_name: str | None = None) -> Path:
    """Return the path to the samples.manifest.json for a given profile."""
    return _profile_dir(profile_name) / "samples.manifest.json"


def ensure_data_dir(profile_name: str | None = None):
    _profile_dir(profile_name).mkdir(parents=True, exist_ok=True)


def list_profiles() -> list[str]:
    """Return sorted list of named profile names."""
    if not PROFILES_DIR.exists():
        return []
    return sorted(
        d.name for d in PROFILES_DIR.iterdir()
        if d.is_dir() and (d / "style-profile.json").exists()
    )


def load_profile(path: Path | None = None, profile_name: str | None = None) -> StyleProfile | None:
    """Load an existing style profile, or return None if not found."""
    p = path or profile_path(profile_name)
    if not p.exists():
        return None
    data = json.loads(p.read_text(encoding="utf-8"))
    return StyleProfile.model_validate(data)


def save_profile(profile: StyleProfile, path: Path | None = None, profile_name: str | None = None):
    """Save a style profile to disk."""
    ensure_data_dir(profile_name)
    p = path or profile_path(profile_name)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(profile.model_dump_json(indent=2), encoding="utf-8")


def load_manifest(profile_name: str | None = None) -> dict:
    """Load the samples manifest (tracks analyzed files by hash)."""
    p = manifest_path(profile_name)
    if not p.exists():
        return {"files": {}}
    return json.loads(p.read_text(encoding="utf-8"))


def save_manifest(manifest: dict, profile_name: str | None = None):
    """Save the samples manifest."""
    ensure_data_dir(profile_name)
    manifest_path(profile_name).write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def file_hash(file_path: Path) -> str:
    """Compute SHA-256 hash of a file."""
    h = hashlib.sha256()
    h.update(file_path.read_bytes())
    return h.hexdigest()


def filter_new_files(files: list[Path], manifest: dict) -> list[Path]:
    """Return only files that are new or changed since last analysis."""
    known = manifest.get("files", {})
    new_files = []
    for f in files:
        fh = file_hash(f)
        if str(f) not in known or known[str(f)] != fh:
            new_files.append(f)
    return new_files


def update_manifest(manifest: dict, files: list[Path]) -> dict:
    """Update manifest with hashes of newly analyzed files."""
    for f in files:
        manifest.setdefault("files", {})[str(f)] = file_hash(f)
    return manifest
