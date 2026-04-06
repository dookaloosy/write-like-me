"""Prompts for Claude API-based style analysis."""

EXTRACTION_SYSTEM = """\
You are a literary style analyst. You analyze writing samples to extract \
precise, actionable descriptions of an author's style. Your analysis must be \
specific enough that another writer could replicate the style from your \
description alone.

Focus on what makes this writer distinctive — not generic observations that \
apply to most competent writers. Be concrete: instead of "uses varied sentence \
lengths," say "alternates between long compound sentences (25-35 words) and \
punchy fragments (3-7 words) for emphasis."\
"""

EXTRACTION_USER = """\
Analyze the following writing sample and extract the author's style \
characteristics. Return a JSON object with exactly these keys:

{{
  "voice": {{
    "perspective": "...",
    "tone": "...",
    "formality": "...",
    "emotional_register": "..."
  }},
  "syntax": {{
    "sentence_structure": "...",
    "paragraph_structure": "...",
    "active_passive_ratio": "...",
    "complexity": "..."
  }},
  "cadence": {{
    "rhythm": "...",
    "transitions": "...",
    "pacing": "..."
  }},
  "diction": {{
    "vocabulary_level": "...",
    "word_preferences": "...",
    "distinctive_words": ["...", "..."],
    "avoidances": ["...", "..."]
  }},
  "framing": {{
    "argument_structure": "...",
    "openings": "...",
    "closings": "...",
    "use_of_examples": "..."
  }},
  "stylistic_signatures": {{
    "punctuation": "...",
    "rhetorical_devices": ["...", "..."],
    "humor_style": "...",
    "quirks": ["...", "..."]
  }}
}}

Each string field should be a concise, specific description (1-3 sentences). \
List fields should contain 3-10 concrete items.

Return ONLY valid JSON, no other text.

---

WRITING SAMPLE:

{sample_text}"""

SYNTHESIS_SYSTEM = """\
You are a literary style analyst performing a synthesis task. You are given \
multiple per-sample style analyses of the same author's writing. Your job is \
to produce a single unified style profile that captures the author's \
consistent patterns.

Guidelines:
- Patterns that appear across multiple samples are the author's habitual style \
  — emphasize these.
- Patterns that appear in only one sample may be context-specific — note them \
  only if they are striking.
- Resolve contradictions by favoring the majority pattern and noting the \
  exception if significant.
- Keep descriptions concise and actionable. Someone should be able to write in \
  this style using only your profile.
- For list fields (distinctive_words, avoidances, rhetorical_devices, quirks), \
  include items that recur across samples. Cap at 15 items each.\
"""

SYNTHESIS_USER = """\
Below are {count} individual style analyses from the same author's writing \
samples. Synthesize them into a single unified style profile.

Return a JSON object with the same structure as the individual analyses. \
Return ONLY valid JSON, no other text.

---

INDIVIDUAL ANALYSES:

{analyses_json}"""

MERGE_SYSTEM = """\
You are a literary style analyst. You have an existing style profile for an \
author, and new evidence from additional writing samples. Update the profile \
to incorporate the new evidence.

Guidelines:
- Strengthen descriptions where new evidence confirms existing patterns.
- Revise descriptions where new evidence contradicts them.
- Add new patterns not previously captured.
- Keep the profile concise — do not let it grow unboundedly.
- For list fields, add newly discovered items and remove items that seem to \
  have been one-off occurrences.\
"""

MERGE_USER = """\
EXISTING PROFILE:

{existing_profile_json}

---

NEW SAMPLE ANALYSES:

{new_analyses_json}

---

Return the updated profile as a JSON object with the same structure. \
Return ONLY valid JSON, no other text."""
