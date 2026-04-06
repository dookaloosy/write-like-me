"""Claude API-based writing style analyzer."""

import json

from write_like_me.analysis.prompts import (
    EXTRACTION_SYSTEM,
    EXTRACTION_USER,
    MERGE_SYSTEM,
    MERGE_USER,
    SYNTHESIS_SYSTEM,
    SYNTHESIS_USER,
)


def _call_claude(api_key: str, system: str, user: str, model: str) -> str:
    """Make a single Claude API call and return the text response."""
    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model=model,
        max_tokens=4096,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return message.content[0].text


def _parse_json_response(text: str) -> dict:
    """Extract JSON from a Claude response, handling markdown fences."""
    text = text.strip()
    if text.startswith("```"):
        # Strip markdown code fences
        lines = text.split("\n")
        lines = lines[1:]  # remove opening fence
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)
    return json.loads(text)


def extract_style(api_key: str, sample_text: str) -> dict:
    """Analyze a single writing sample and extract style characteristics.

    Uses Haiku for cost efficiency on per-sample extraction.
    """
    response = _call_claude(
        api_key=api_key,
        system=EXTRACTION_SYSTEM,
        user=EXTRACTION_USER.format(sample_text=sample_text),
        model="claude-haiku-4-5-20251001",
    )
    return _parse_json_response(response)


def synthesize_profile(api_key: str, analyses: list[dict]) -> dict:
    """Synthesize multiple per-sample analyses into a unified profile.

    Uses Sonnet for higher quality reasoning on the synthesis step.
    """
    response = _call_claude(
        api_key=api_key,
        system=SYNTHESIS_SYSTEM,
        user=SYNTHESIS_USER.format(
            count=len(analyses),
            analyses_json=json.dumps(analyses, indent=2),
        ),
        model="claude-sonnet-4-6-20250514",
    )
    return _parse_json_response(response)


def merge_profile(api_key: str, existing: dict, new_analyses: list[dict]) -> dict:
    """Update an existing profile with new sample analyses.

    Uses Sonnet for quality on the merge step.
    """
    response = _call_claude(
        api_key=api_key,
        system=MERGE_SYSTEM,
        user=MERGE_USER.format(
            existing_profile_json=json.dumps(existing, indent=2),
            new_analyses_json=json.dumps(new_analyses, indent=2),
        ),
        model="claude-sonnet-4-6-20250514",
    )
    return _parse_json_response(response)
