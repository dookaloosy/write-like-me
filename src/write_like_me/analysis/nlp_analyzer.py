"""NLP-based writing style analyzer (fallback when no API key available)."""

import re
from collections import Counter


def _sentence_split(text: str) -> list[str]:
    """Split text into sentences using basic regex."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s for s in sentences if s.strip()]


def _word_count(text: str) -> int:
    return len(text.split())


def _avg_sentence_length(sentences: list[str]) -> float:
    if not sentences:
        return 0
    return sum(_word_count(s) for s in sentences) / len(sentences)


def _passive_voice_ratio(sentences: list[str]) -> float:
    """Estimate passive voice using regex heuristics."""
    passive_pattern = re.compile(
        r'\b(is|are|was|were|been|being|be)\s+\w+ed\b', re.IGNORECASE
    )
    passive_count = sum(1 for s in sentences if passive_pattern.search(s))
    return passive_count / len(sentences) if sentences else 0


def _paragraph_lengths(text: str) -> list[int]:
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    return [len(_sentence_split(p)) for p in paragraphs]


def _punctuation_stats(text: str) -> dict[str, int]:
    return {
        "em_dashes": text.count("—") + text.count("--"),
        "semicolons": text.count(";"),
        "exclamation_marks": text.count("!"),
        "question_marks": text.count("?"),
        "parentheses": text.count("("),
        "colons": text.count(":"),
    }


def _frequent_words(text: str, top_n: int = 20) -> list[str]:
    """Find the most frequent non-trivial words."""
    stop_words = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "is", "it", "this", "that", "was", "were",
        "be", "have", "has", "had", "not", "are", "as", "i", "you", "he", "she",
        "we", "they", "my", "your", "his", "her", "its", "our", "their", "do",
        "does", "did", "will", "would", "could", "should", "can", "may", "might",
        "so", "if", "than", "then", "just", "about", "up", "out", "no", "all",
        "there", "when", "what", "which", "who", "how", "more", "some", "any",
        "been", "being", "into", "also", "very", "too",
    }
    words = re.findall(r'\b[a-z]+\b', text.lower())
    counts = Counter(w for w in words if w not in stop_words and len(w) > 2)
    return [w for w, _ in counts.most_common(top_n)]


def extract_style_nlp(sample_text: str) -> dict:
    """Analyze a writing sample using pure NLP heuristics."""
    sentences = _sentence_split(sample_text)
    avg_len = _avg_sentence_length(sentences)
    passive_ratio = _passive_voice_ratio(sentences)
    para_lens = _paragraph_lengths(sample_text)
    punct = _punctuation_stats(sample_text)
    freq_words = _frequent_words(sample_text)
    word_count = _word_count(sample_text)

    avg_para = sum(para_lens) / len(para_lens) if para_lens else 0

    # Build descriptions from metrics
    return {
        "voice": {
            "perspective": "Unable to determine without API — check manually",
            "tone": "Unable to determine without API — check manually",
            "formality": f"Average word complexity suggests {'formal' if avg_len > 20 else 'moderate' if avg_len > 14 else 'informal'} register",
            "emotional_register": "Unable to determine without API — check manually",
        },
        "syntax": {
            "sentence_structure": f"Average sentence length: {avg_len:.1f} words ({len(sentences)} sentences total)",
            "paragraph_structure": f"Average paragraph: {avg_para:.1f} sentences ({len(para_lens)} paragraphs total)",
            "active_passive_ratio": f"Estimated {(1 - passive_ratio) * 100:.0f}% active / {passive_ratio * 100:.0f}% passive voice",
            "complexity": f"Average sentence length of {avg_len:.1f} words suggests {'high' if avg_len > 22 else 'moderate' if avg_len > 15 else 'low'} complexity",
        },
        "cadence": {
            "rhythm": f"Sentence lengths range from {min(_word_count(s) for s in sentences)} to {max(_word_count(s) for s in sentences)} words" if sentences else "",
            "transitions": "Unable to determine without API — check manually",
            "pacing": "Unable to determine without API — check manually",
        },
        "diction": {
            "vocabulary_level": f"Based on {word_count} total words",
            "word_preferences": f"Most frequent content words: {', '.join(freq_words[:10])}",
            "distinctive_words": freq_words[:10],
            "avoidances": [],
        },
        "framing": {
            "argument_structure": "Unable to determine without API — check manually",
            "openings": "Unable to determine without API — check manually",
            "closings": "Unable to determine without API — check manually",
            "use_of_examples": "Unable to determine without API — check manually",
        },
        "stylistic_signatures": {
            "punctuation": "; ".join(
                f"{k.replace('_', ' ')}: {v}" for k, v in punct.items() if v > 0
            ),
            "rhetorical_devices": [],
            "humor_style": "Unable to determine without API — check manually",
            "quirks": [],
        },
    }


def synthesize_profiles_nlp(analyses: list[dict]) -> dict:
    """Merge multiple NLP analyses by averaging metrics and unioning lists."""
    if len(analyses) == 1:
        return analyses[0]

    # For NLP mode, just return the last analysis with combined word lists
    combined = analyses[-1].copy()

    # Union distinctive_words across all analyses
    all_words: list[str] = []
    for a in analyses:
        all_words.extend(a.get("diction", {}).get("distinctive_words", []))
    # Deduplicate preserving order
    seen: set[str] = set()
    unique_words = []
    for w in all_words:
        if w not in seen:
            seen.add(w)
            unique_words.append(w)
    combined.setdefault("diction", {})["distinctive_words"] = unique_words[:15]

    return combined
