"""Orchestrator: ties parsers to analysis pipeline and produces profiles."""

from datetime import datetime
from pathlib import Path

import click

from write_like_me.analysis.profile_schema import StyleProfile
from write_like_me.parsers import find_samples, parse_file
from write_like_me.profile import (
    filter_new_files,
    load_manifest,
    load_profile,
    profile_path,
    save_manifest,
    save_profile,
    update_manifest,
)


def run_analysis(
    path: str,
    append: bool = False,
    api_key: str | None = None,
    output_path: str | None = None,
    profile_name: str | None = None,
):
    """Main analysis pipeline."""
    sample_path = Path(path)
    files = find_samples(sample_path)

    if not files:
        click.echo(f"No supported files found in {path}")
        raise SystemExit(1)

    click.echo(f"Found {len(files)} file(s)")

    # Filter already-analyzed files in append mode
    manifest = load_manifest(profile_name=profile_name) if append else {"files": {}}
    if append:
        files = filter_new_files(files, manifest)
        if not files:
            click.echo("All files already analyzed. Nothing new to process.")
            return
        skipped = len(find_samples(sample_path)) - len(files)
        if skipped > 0:
            click.echo(f"Skipped {skipped} already-analyzed file(s)")

    click.echo(f"Parsing {len(files)} file(s)...")

    # Parse all files
    samples: list[tuple[Path, str]] = []
    for f in files:
        try:
            text = parse_file(f)
            if text.strip():
                samples.append((f, text))
                click.echo(f"  Parsed: {f.name}")
            else:
                click.echo(f"  Skipped (empty): {f.name}")
        except Exception as e:
            click.echo(f"  Error parsing {f.name}: {e}")

    if not samples:
        click.echo("No content extracted from any files.")
        raise SystemExit(1)

    # Choose analyzer
    if api_key:
        click.echo("Analyzing with Claude API...")
        profile_data = _analyze_with_api(api_key, samples, append, profile_name)
    else:
        click.echo("No API key — using NLP fallback analysis...")
        profile_data = _analyze_with_nlp(samples, append)

    # Build final profile
    total_words = sum(len(text.split()) for _, text in samples)
    existing = load_profile(profile_name=profile_name) if append else None

    profile_data["meta"] = {
        "version": "1.0",
        "generated_at": datetime.now().isoformat(),
        "sample_count": (
            (existing.meta.sample_count if existing else 0) + len(samples)
        ),
        "total_word_count": (
            (existing.meta.total_word_count if existing else 0) + total_words
        ),
        "sample_files": (
            (existing.meta.sample_files if existing else [])
            + [f.name for f, _ in samples]
        ),
    }

    profile = StyleProfile.model_validate(profile_data)
    out = Path(output_path) if output_path else None
    save_profile(profile, out, profile_name=profile_name)

    # Update manifest
    manifest = update_manifest(manifest, [f for f, _ in samples])
    save_manifest(manifest, profile_name=profile_name)

    dest = out or profile_path(profile_name)
    click.echo(f"Profile saved to {dest}")
    click.echo(f"  {len(samples)} sample(s), {total_words} words analyzed")


def _analyze_with_api(
    api_key: str,
    samples: list[tuple[Path, str]],
    append: bool,
    profile_name: str | None = None,
) -> dict:
    """Two-phase Claude API analysis."""
    from write_like_me.analysis.claude_analyzer import (
        extract_style,
        merge_profile,
        synthesize_profile,
    )

    # Phase 1: per-sample extraction
    click.echo("Phase 1: Extracting style from each sample...")
    analyses = []
    for f, text in samples:
        click.echo(f"  Analyzing: {f.name}")
        analysis = extract_style(api_key, text)
        analyses.append(analysis)

    # Phase 2: synthesize or merge
    if append:
        existing = load_profile(profile_name=profile_name)
        if existing:
            click.echo("Phase 2: Merging with existing profile...")
            return merge_profile(
                api_key,
                existing.model_dump(exclude={"meta"}),
                analyses,
            )

    click.echo("Phase 2: Synthesizing unified profile...")
    return synthesize_profile(api_key, analyses)


def _analyze_with_nlp(
    samples: list[tuple[Path, str]],
    append: bool,
) -> dict:
    """NLP fallback analysis."""
    from write_like_me.analysis.nlp_analyzer import (
        extract_style_nlp,
        synthesize_profiles_nlp,
    )

    analyses = []
    for f, text in samples:
        click.echo(f"  Analyzing: {f.name}")
        analysis = extract_style_nlp(text)
        analyses.append(analysis)

    return synthesize_profiles_nlp(analyses)
