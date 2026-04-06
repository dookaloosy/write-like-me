"""CLI entry point for write-like-me."""

import json
import re

import click

from write_like_me.analyzer import run_analysis
from write_like_me.installer import install_skill as _install_skill
from write_like_me.parsers import find_samples, parse_file
from write_like_me.profile import (
    load_profile,
    load_manifest,
    filter_new_files,
    list_profiles,
    profile_path,
    DATA_DIR,
    PROFILES_DIR,
)

_PROFILE_NAME_RE = re.compile(r"^[a-zA-Z0-9_-]+$")


class ProfileNameType(click.ParamType):
    name = "profile"

    def convert(self, value, param, ctx):
        if value is not None and not _PROFILE_NAME_RE.match(value):
            self.fail(
                f"'{value}' is not a valid profile name. "
                "Use only letters, numbers, hyphens, and underscores.",
                param, ctx,
            )
        return value


PROFILE_NAME = ProfileNameType()


@click.group()
def main():
    """Analyze your writing style and teach Claude to write like you."""


@main.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--append", is_flag=True, help="Add new samples to an existing profile.")
@click.option("--api-key", envvar="ANTHROPIC_API_KEY", default=None, help="Anthropic API key.")
@click.option("--no-api", is_flag=True, help="Use NLP fallback instead of API.")
@click.option(
    "--output",
    type=click.Path(),
    default=None,
    help="Custom output path for the profile.",
)
@click.option("--profile", type=PROFILE_NAME, default=None, help="Named profile (e.g., 'academic', 'casual').")
def analyze(path, append, api_key, no_api, output, profile):
    """Analyze writing samples and build a style profile."""
    run_analysis(
        path=path,
        append=append,
        api_key=None if no_api else api_key,
        output_path=output,
        profile_name=profile,
    )


@main.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--append", is_flag=True, help="Skip already-analyzed files.")
@click.option("--profile", type=PROFILE_NAME, default=None, help="Named profile to filter against.")
def parse(path, append, profile):
    """Extract text from writing samples as JSON."""
    from pathlib import Path

    sample_path = Path(path)
    files = find_samples(sample_path)
    if not files:
        click.echo("No supported files found.", err=True)
        raise SystemExit(1)

    if append:
        manifest = load_manifest(profile_name=profile)
        files = filter_new_files(files, manifest)
        if not files:
            click.echo("All files already analyzed.", err=True)
            raise SystemExit(0)

    output = {}
    for f in files:
        try:
            text = parse_file(f)
            if text.strip():
                output[str(f)] = text
        except Exception as e:
            click.echo(f"Error parsing {f.name}: {e}", err=True)

    if not output:
        click.echo("No text content extracted from any files.", err=True)
        raise SystemExit(1)

    click.echo(json.dumps(output, indent=2))


@main.command()
@click.option("--json", "as_json", is_flag=True, help="Output raw JSON.")
@click.option("--profile", type=PROFILE_NAME, default=None, help="Named profile to display.")
def show(as_json, profile):
    """Display the current style profile."""
    loaded = load_profile(profile_name=profile)
    if loaded is None:
        label = f"profile '{profile}'" if profile else "style profile"
        click.echo(f"No {label} found. Run 'write-like-me analyze' first.")
        names = list_profiles()
        if names and not profile:
            click.echo(f"\nNamed profiles available: {', '.join(names)}")
            click.echo("Use --profile <name> to select one.")
        raise SystemExit(1)

    if as_json:
        click.echo(loaded.model_dump_json(indent=2))
    else:
        _pretty_print(loaded, profile)


@main.command("save-profile")
@click.argument("json_file", type=click.Path(exists=True))
@click.option("--files", multiple=True, help="Sample file paths to track in manifest.")
@click.option("--profile", type=PROFILE_NAME, default=None, help="Named profile to save to.")
def save_profile_cmd(json_file, files, profile):
    """Save a style profile JSON file."""
    from pathlib import Path
    from write_like_me.profile import save_profile, save_manifest, update_manifest, load_manifest
    from write_like_me.analysis.profile_schema import StyleProfile

    data = json.loads(Path(json_file).read_text(encoding="utf-8"))
    validated = StyleProfile.model_validate(data)

    # Reject profiles where no style content was actually provided
    if not validated.voice.perspective and not validated.voice.tone:
        click.echo("Profile is empty — no style content found in JSON.", err=True)
        raise SystemExit(1)

    save_profile(validated, profile_name=profile)
    click.echo(f"Profile saved to {profile_path(profile)}")

    if files:
        manifest = load_manifest(profile_name=profile)
        manifest = update_manifest(manifest, [Path(f) for f in files])
        save_manifest(manifest, profile_name=profile)
        click.echo(f"Manifest updated with {len(files)} file(s)")


@main.command("install-skill")
def install_skill():
    """Install the Claude Code skills."""
    _install_skill()


@main.command("profiles")
def profiles_cmd():
    """List all named profiles."""
    names = list_profiles()
    # Check for default profile
    default_exists = profile_path(None).exists()

    if not names and not default_exists:
        click.echo("No profiles found. Run 'write-like-me analyze' to create one.")
        return

    if default_exists:
        click.echo("  (default)  — " + str(profile_path(None)))
    for name in names:
        click.echo(f"  {name:<10} — {profile_path(name)}")


def _pretty_print(profile, profile_name=None):
    """Pretty-print a style profile to the terminal."""
    data = profile.model_dump()
    meta = data.pop("meta", {})

    title = "Write Like Me — Style Profile"
    if profile_name:
        title += f" ({profile_name})"
    click.secho(title, bold=True)
    click.echo(f"  Samples: {meta.get('sample_count', '?')}  |  "
               f"Words: {meta.get('total_word_count', '?')}  |  "
               f"Generated: {meta.get('generated_at', '?')}")
    click.echo()

    for section, fields in data.items():
        click.secho(f"  {section.replace('_', ' ').title()}", bold=True)
        if isinstance(fields, dict):
            for key, value in fields.items():
                label = key.replace("_", " ").title()
                if isinstance(value, list):
                    click.echo(f"    {label}: {', '.join(str(v) for v in value)}")
                else:
                    click.echo(f"    {label}: {value}")
        click.echo()
