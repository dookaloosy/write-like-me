"""Tests for the NLP fallback analyzer."""

from write_like_me.analysis.nlp_analyzer import extract_style_nlp, synthesize_profiles_nlp


SAMPLE_TEXT = """\
The thing about coffee is that nobody talks about it honestly. They talk \
about the ritual. But the actual experience of drinking coffee gets glossed over.

Here's what I mean. You wake up. Your brain is running at maybe forty percent. \
You shuffle to the kitchen and you make coffee not because you're a connoisseur \
but because you're a mammal who needs to function.

I drink my coffee black. Not because I'm making a statement — because I'm lazy \
and I like the taste.
"""


def test_extract_style_nlp_returns_all_sections():
    result = extract_style_nlp(SAMPLE_TEXT)
    assert "voice" in result
    assert "syntax" in result
    assert "cadence" in result
    assert "diction" in result
    assert "framing" in result
    assert "stylistic_signatures" in result


def test_extract_style_nlp_detects_punctuation():
    result = extract_style_nlp(SAMPLE_TEXT)
    punct = result["stylistic_signatures"]["punctuation"]
    assert "em dashes" in punct


def test_extract_style_nlp_finds_words():
    result = extract_style_nlp(SAMPLE_TEXT)
    words = result["diction"]["distinctive_words"]
    assert "coffee" in words


def test_synthesize_single():
    a = extract_style_nlp(SAMPLE_TEXT)
    result = synthesize_profiles_nlp([a])
    assert result == a


def test_synthesize_multiple():
    a1 = extract_style_nlp(SAMPLE_TEXT)
    a2 = extract_style_nlp("The sunset was beautiful. It reminded me of home.")
    result = synthesize_profiles_nlp([a1, a2])
    assert "distinctive_words" in result["diction"]
