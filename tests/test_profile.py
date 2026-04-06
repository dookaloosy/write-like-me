"""Tests for profile I/O and manifest management."""

from pathlib import Path

from write_like_me.analysis.profile_schema import StyleProfile
from write_like_me.profile import (
    file_hash,
    filter_new_files,
    save_profile,
    load_profile,
    update_manifest,
)


def test_profile_roundtrip(tmp_path):
    profile = StyleProfile()
    profile.meta.sample_count = 3
    profile.voice.tone = "conversational"

    out = tmp_path / "profile.json"
    save_profile(profile, out)
    loaded = load_profile(out)

    assert loaded is not None
    assert loaded.meta.sample_count == 3
    assert loaded.voice.tone == "conversational"


def test_profile_not_found(tmp_path):
    assert load_profile(tmp_path / "nonexistent.json") is None


def test_file_hash_consistency(tmp_path):
    f = tmp_path / "test.txt"
    f.write_text("hello world")
    h1 = file_hash(f)
    h2 = file_hash(f)
    assert h1 == h2


def test_filter_new_files(tmp_path):
    f1 = tmp_path / "a.txt"
    f2 = tmp_path / "b.txt"
    f1.write_text("hello")
    f2.write_text("world")

    manifest = {"files": {}}
    manifest = update_manifest(manifest, [f1])

    new = filter_new_files([f1, f2], manifest)
    assert len(new) == 1
    assert new[0] == f2
