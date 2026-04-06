"""Pydantic models for the writing style profile."""

from datetime import datetime

from pydantic import BaseModel, Field


class ProfileMeta(BaseModel):
    version: str = "1.0"
    generated_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    sample_count: int = 0
    total_word_count: int = 0
    sample_files: list[str] = Field(default_factory=list)


class Voice(BaseModel):
    perspective: str = ""
    tone: str = ""
    formality: str = ""
    emotional_register: str = ""


class Syntax(BaseModel):
    sentence_structure: str = ""
    paragraph_structure: str = ""
    active_passive_ratio: str = ""
    complexity: str = ""


class Cadence(BaseModel):
    rhythm: str = ""
    transitions: str = ""
    pacing: str = ""


class Diction(BaseModel):
    vocabulary_level: str = ""
    word_preferences: str = ""
    distinctive_words: list[str] = Field(default_factory=list)
    avoidances: list[str] = Field(default_factory=list)


class Framing(BaseModel):
    argument_structure: str = ""
    openings: str = ""
    closings: str = ""
    use_of_examples: str = ""


class StylisticSignatures(BaseModel):
    punctuation: str = ""
    rhetorical_devices: list[str] = Field(default_factory=list)
    humor_style: str = ""
    quirks: list[str] = Field(default_factory=list)


class StyleProfile(BaseModel):
    meta: ProfileMeta = Field(default_factory=ProfileMeta)
    voice: Voice = Field(default_factory=Voice)
    syntax: Syntax = Field(default_factory=Syntax)
    cadence: Cadence = Field(default_factory=Cadence)
    diction: Diction = Field(default_factory=Diction)
    framing: Framing = Field(default_factory=Framing)
    stylistic_signatures: StylisticSignatures = Field(default_factory=StylisticSignatures)
