"""Install the Claude Code skills."""

import shutil
import sys
from pathlib import Path

import click

TEMPLATE_DIR = Path(__file__).parent.parent.parent / "skill_template"

SKILLS = {
    "write-like-me": "SKILL.md.template",
    "analyze-my-writing": "analyze-my-writing.SKILL.md.template",
}


def _detect_cli_path() -> str:
    """Detect the correct path to the write-like-me binary.

    If installed via pipx/uv (on PATH), returns the short name.
    If in a manual venv, returns the full path.
    """
    on_path = shutil.which("write-like-me")
    if on_path:
        return "write-like-me"
    # Fall back to the binary next to the current Python interpreter
    return str(Path(sys.executable).parent / "write-like-me")


def _get_template(filename: str) -> str:
    """Load a skill template bundled with the package."""
    # Try local (dev install / editable)
    local = TEMPLATE_DIR / filename
    if local.exists():
        return local.read_text(encoding="utf-8")
    # Fallback: package resources (pip-installed)
    from importlib import resources
    try:
        return (
            resources.files("write_like_me")
            .joinpath("skill_template", filename)
            .read_text(encoding="utf-8")
        )
    except (FileNotFoundError, TypeError):
        pass
    raise FileNotFoundError(
        f"Could not find {filename}. "
        "Reinstall write-like-me or run from the project directory."
    )


def install_skill():
    """Install both /write-like-me and /analyze-writing skills."""
    cli_path = _detect_cli_path()

    for skill_name, template_file in SKILLS.items():
        template = _get_template(template_file)
        skill_content = template.replace("{{CLI_PATH}}", cli_path)

        skill_dir = Path.home() / ".claude" / "skills" / skill_name
        skill_dir.mkdir(parents=True, exist_ok=True)
        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text(skill_content, encoding="utf-8")

        click.echo(f"Installed /{ skill_name} → {skill_file}")

    click.echo(f"\nCLI path: {cli_path}")
    click.echo("Skills available in Claude Code:")
    click.echo("  /analyze-my-writing <path> — analyze your writing samples")
    click.echo("  /write-like-me <prompt>   — write in your style")
